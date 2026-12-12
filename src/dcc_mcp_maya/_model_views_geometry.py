"""Extract only one selected mesh. Rasterization belongs to the broker worker."""

from __future__ import annotations

import base64
import math
import struct
import tempfile
from pathlib import Path
from typing import Any, Dict

MAX_VERTICES = 16384
MAX_TRIANGLES = 32768
MAX_VIEW_SIZE = 384
MAX_VIEW_BYTES = 384 * 1024


def _pack_mesh(mesh: Any, space: Any) -> Dict[str, Any]:
    """Use Maya's triangulation, including concave faces. Never send partial topology."""
    count = int(mesh.numVertices)
    faces = int(mesh.numPolygons)
    if not 0 < count <= MAX_VERTICES or not 0 < faces <= MAX_TRIANGLES:
        raise ValueError("mesh_size_limit")
    if mesh.numFaceVertices > 3 * MAX_TRIANGLES:
        raise ValueError("mesh_size_limit")
    _, indices = mesh.getTriangles()
    index_count = len(indices)
    if not 0 < index_count <= MAX_TRIANGLES * 3 or index_count % 3:
        raise ValueError("triangle_limit")
    points = mesh.getPoints(space)
    if len(points) != count:
        raise ValueError("mesh_changed")
    xyz = struct.Struct("<fff")
    data = bytearray(count * xyz.size)
    for i, point in enumerate(points):
        if not all(math.isfinite(v) and abs(v) < 1e20 for v in (point.x, point.y, point.z)):
            raise ValueError("invalid_coordinates")
        xyz.pack_into(data, i * xyz.size, point.x, point.y, point.z)
    values = list(indices)
    if min(values) < 0 or max(values) >= count:
        raise ValueError("invalid_topology")
    return {
        "encoding": "f32le-u32le",
        "vertex_count": count,
        "triangle_count": index_count // 3,
        "positions": base64.b64encode(data).decode("ascii"),
        "triangles": base64.b64encode(struct.pack("<{}I".format(index_count), *values)).decode("ascii"),
        "space": "world",
        "unit": "cm",
    }


def extract_mesh(cmds: Any, node: str) -> Dict[str, Any]:
    """Resolve one non-intermediate shape without changing Maya's active selection."""
    from maya.api import OpenMaya as om  # noqa: PLC0415

    if cmds.nodeType(node) == "mesh":
        shapes = [] if cmds.getAttr(node + ".intermediateObject") else [node]
    else:
        shapes = cmds.listRelatives(node, shapes=True, noIntermediate=True, type="mesh", fullPath=True) or []
    if len(shapes) != 1:
        raise ValueError("single_mesh_required")
    selection = om.MSelectionList()
    selection.add(shapes[0])
    mesh = om.MFnMesh(selection.getDagPath(0))
    return _pack_mesh(mesh, om.MSpace.kWorld)


def current_viewport(cmds: Any) -> Dict[str, Any]:
    """Read the displayed viewport only. Do not refresh, move a camera or change the frame."""
    if cmds.about(batch=True):
        raise RuntimeError("no_interactive_view")
    from maya.api import OpenMaya as om  # noqa: PLC0415
    from maya.api import OpenMayaUI as ui  # noqa: PLC0415

    if ui.M3dView.numberOf3dViews() < 1:
        raise RuntimeError("no_model_view")
    view = ui.M3dView.active3dView()
    width, height = view.portWidth(), view.portHeight()
    if min(width, height) < 1 or width * height > 16777216:
        raise RuntimeError("viewport_size_limit")
    camera = view.getCamera().fullPathName()
    image = om.MImage()
    view.readColorBuffer(image, True)
    width, height = image.getSize()
    if not width or not height:
        raise RuntimeError("empty_viewport")
    if max(width, height) > MAX_VIEW_SIZE:
        scale = MAX_VIEW_SIZE / float(max(width, height))
        image.resize(max(1, int(width * scale)), max(1, int(height * scale)), False)
    width, height = image.getSize()
    if not 0 < max(width, height) <= MAX_VIEW_SIZE:
        raise RuntimeError("viewport_size_limit")
    with tempfile.TemporaryDirectory(prefix="dcc-buddy-viewport-") as work:
        path = Path(work) / "current.png"
        image.writeToFile(str(path), "png")
        with path.open("rb") as handle:
            data = handle.read(MAX_VIEW_BYTES + 1)
    if len(data) > MAX_VIEW_BYTES or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("invalid_viewport")
    return {
        "kind": "current_viewport",
        "png": base64.b64encode(data).decode("ascii"),
        "width": width,
        "height": height,
        "camera": camera,
    }
