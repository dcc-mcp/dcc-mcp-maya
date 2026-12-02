"""Shared, read-only Maya viewport capture preflight and PNG frame validation."""

from __future__ import annotations

import struct
import zlib
from typing import Any, Dict, List, Optional

from dcc_mcp_core.skill import skill_error

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_PNG_CHANNELS = {
    0: 1,  # grayscale
    2: 3,  # RGB
    4: 2,  # grayscale + alpha
    6: 4,  # RGBA
}
_MAX_PNG_PIXELS = 8192 * 8192


def _paeth_predictor(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def inspect_png_frame_uniformity(png_bytes: bytes) -> Dict[str, Any]:
    """Inspect a PNG payload using stdlib ``struct`` + ``zlib`` for uniform frames.

    Returns ``{"checked": False, "is_uniform": False, ...}`` when ``png_bytes`` is
    not a full standard PNG (for example, lightweight mock byte fixtures in unit
    tests or unsupported interlaced/indexed PNG variants). For valid 8-bit or
    16-bit grayscale/RGB/RGBA PNG images, returns ``checked=True`` and
    ``is_uniform=True`` when every decoded pixel has the exact same value.
    """
    if not isinstance(png_bytes, (bytes, bytearray)) or len(png_bytes) < 33 or not png_bytes.startswith(_PNG_SIGNATURE):
        return {"checked": False, "is_uniform": False, "reason": "not_png"}

    offset = len(_PNG_SIGNATURE)
    ihdr = None
    idat_chunks: List[bytes] = []
    total_len = len(png_bytes)
    while offset + 8 <= total_len:
        length, chunk_type = struct.unpack(">I4s", png_bytes[offset : offset + 8])
        offset += 8
        if offset + length + 4 > total_len:
            return {"checked": False, "is_uniform": False, "reason": "truncated_png"}
        chunk_data = png_bytes[offset : offset + length]
        offset += length + 4  # skip chunk data + CRC
        if chunk_type == b"IHDR":
            if length != 13:
                return {"checked": False, "is_uniform": False, "reason": "invalid_ihdr"}
            ihdr = struct.unpack(">IIBBBBB", chunk_data)
        elif chunk_type == b"IDAT":
            idat_chunks.append(chunk_data)
        elif chunk_type == b"IEND":
            break

    if ihdr is None or not idat_chunks:
        return {"checked": False, "is_uniform": False, "reason": "missing_chunks"}

    width, height, bit_depth, color_type, compression, filter_method, interlace = ihdr
    if (
        width <= 0
        or height <= 0
        or width * height > _MAX_PNG_PIXELS
        or compression != 0
        or filter_method != 0
        or interlace != 0
        or bit_depth not in (8, 16)
        or color_type not in _PNG_CHANNELS
    ):
        return {"checked": False, "is_uniform": False, "reason": "unsupported_png_format"}

    channels = _PNG_CHANNELS[color_type]
    bytes_per_sample = bit_depth // 8
    bpp = channels * bytes_per_sample
    stride = width * bpp
    expected_size = height * (1 + stride)
    try:
        raw = zlib.decompress(b"".join(idat_chunks))
    except zlib.error:
        return {"checked": False, "is_uniform": False, "reason": "corrupt_idat"}

    if len(raw) != expected_size:
        return {"checked": False, "is_uniform": False, "reason": "unexpected_scanline_size"}

    prev_row = bytearray(stride)
    first_pixel: Optional[bytes] = None
    pos = 0
    for _y in range(height):
        filter_type = raw[pos]
        pos += 1
        scanline = raw[pos : pos + stride]
        pos += stride
        recon = bytearray(stride)
        if filter_type == 0:
            recon[:] = scanline
        elif filter_type == 1:
            for i in range(stride):
                left = recon[i - bpp] if i >= bpp else 0
                recon[i] = (scanline[i] + left) & 0xFF
        elif filter_type == 2:
            for i in range(stride):
                recon[i] = (scanline[i] + prev_row[i]) & 0xFF
        elif filter_type == 3:
            for i in range(stride):
                left = recon[i - bpp] if i >= bpp else 0
                up = prev_row[i]
                recon[i] = (scanline[i] + ((left + up) >> 1)) & 0xFF
        elif filter_type == 4:
            for i in range(stride):
                left = recon[i - bpp] if i >= bpp else 0
                up = prev_row[i]
                up_left = prev_row[i - bpp] if i >= bpp else 0
                recon[i] = (scanline[i] + _paeth_predictor(left, up, up_left)) & 0xFF
        else:
            return {"checked": False, "is_uniform": False, "reason": "unsupported_filter"}

        row_bytes = bytes(recon)
        if first_pixel is None:
            first_pixel = row_bytes[:bpp]
        if row_bytes != first_pixel * width:
            return {
                "checked": True,
                "is_uniform": False,
                "width": width,
                "height": height,
                "color_type": color_type,
                "bit_depth": bit_depth,
            }
        prev_row = recon

    assert first_pixel is not None
    sample_fmt = ">{}H".format(channels) if bit_depth == 16 else "{}B".format(channels)
    pixel_tuple = struct.unpack(sample_fmt, first_pixel)
    return {
        "checked": True,
        "is_uniform": True,
        "width": width,
        "height": height,
        "color_type": color_type,
        "bit_depth": bit_depth,
        "uniform_pixel": pixel_tuple,
    }


def validate_captured_png(png_bytes: bytes, *, allow_uniform: bool = False) -> Optional[Dict[str, Any]]:
    """Return a typed ``UNIFORM_CAPTURE`` error when a valid PNG is solid-colored."""
    if allow_uniform:
        return None
    inspection = inspect_png_frame_uniformity(png_bytes)
    if not inspection.get("is_uniform"):
        return None
    return skill_error(
        "Viewport capture produced a uniform solid-color image",
        "All pixels in the captured PNG have the identical value {}; VP2 likely failed to render.".format(
            list(inspection["uniform_pixel"])
        ),
        possible_solutions=[
            "Use maya_render__render_frame with preview-sized dimensions when VP2 produces a blank or solid frame.",
            "Ensure the Maya main window and model panel are visible and unobstructed.",
            "Retry with view_fit=True so the camera frames scene geometry.",
        ],
        error_code="UNIFORM_CAPTURE",
        capture_width=inspection["width"],
        capture_height=inspection["height"],
        uniform_pixel=list(inspection["uniform_pixel"]),
    )


def inspect_viewport_capture_availability(cmds: Any) -> Dict[str, Any]:
    """Return whether viewport capture has a visible GUI rendering surface.

    Batch Maya has no main window and retains the existing off-screen capture
    path.  Interactive Maya must have both a visible main window and a visible
    model panel; otherwise VP2 may write a valid-looking solid white image.
    """
    try:
        batch = bool(cmds.about(batch=True))
    except Exception:  # noqa: BLE001
        batch = False

    window_exists: Optional[bool] = None
    window_visible: Optional[bool] = None
    try:
        window_exists = bool(cmds.window("MayaWindow", exists=True))
        if window_exists:
            window_visible = bool(cmds.window("MayaWindow", query=True, visible=True))
    except Exception:  # noqa: BLE001
        pass

    panels: List[str] = []
    visible_panels: List[str] = []
    try:
        panels = [str(panel) for panel in (cmds.getPanel(type="modelPanel") or [])]
        visible = set(str(panel) for panel in (cmds.getPanel(visiblePanels=True) or []))
        visible_panels = [panel for panel in panels if panel in visible]
    except Exception:  # noqa: BLE001
        pass

    reason: Optional[str] = None
    if not batch and window_exists and window_visible is False:
        reason = "maya_window_hidden"
    elif not batch and not visible_panels:
        reason = "no_visible_model_panel"

    return {
        "available": reason is None,
        "reason": reason,
        "batch": batch,
        "maya_window_exists": window_exists,
        "maya_window_visible": window_visible,
        "model_panels": panels,
        "visible_model_panels": visible_panels,
    }


def viewport_capture_preflight(cmds: Any) -> Optional[Dict[str, Any]]:
    """Return a typed tool error when interactive viewport capture is unsafe."""
    availability = inspect_viewport_capture_availability(cmds)
    if availability["available"]:
        return None
    return skill_error(
        "Maya viewport is unavailable for capture",
        "Interactive viewport capture requires a visible Maya window and model panel.",
        error_code="MAYA_VIEWPORT_UNAVAILABLE",
        reason=availability["reason"],
        maya_window_exists=availability["maya_window_exists"],
        maya_window_visible=availability["maya_window_visible"],
        model_panels=availability["model_panels"],
        visible_model_panels=availability["visible_model_panels"],
        possible_solutions=[
            "Make the Maya main window and a model panel visible, then retry.",
            "Use maya_render__render_frame when an interactive viewport is unavailable.",
        ],
    )
