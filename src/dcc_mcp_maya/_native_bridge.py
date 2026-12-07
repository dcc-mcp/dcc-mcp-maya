"""Read-only probe for Autodesk Maya 2027's native MCP services.

Why this module exists
======================
Maya 2027 (branch ``2027.3`` and later) ships **two independent, first-party
MCP services** alongside this adapter:

``Assistant`` (Autodesk Assistant)
    Created by ``cmds.initializeMCP()`` followed by
    ``cmds.adpAssistant(aiAssistant=True)``.  Its behaviour is controlled by
    the ``Assistant`` optionVar category (``mcpServerEnabled``,
    ``mcpAllowReadOnlyTools``, ``mcpAllowTrustedScripting``,
    ``mcpShowScriptPreview``) and, when set, the
    ``ADSK_MAYA_MCP_LEVEL_ASSISTANT`` environment variable.

``Bridge`` (third-party MCP bridge)
    A stateless Streamable-HTTP listener on ``127.0.0.1`` bound to the port
    range ``27210``–``27219`` and served under ``/mcp``.  It only starts when
    the user explicitly opens it (``cmds.mcpBridge(open=True)``); the
    ``mcpBridgeEnabled`` optionVar is transient and deliberately defaults to
    false so a third-party surface is never restored without a request.

Neither service writes the ``.dcc-mcp`` registry, and both are single-tenant
on Maya's main thread — so the only real interaction between them and this
adapter is main-thread serialisation, not port, transport, or registry
contention.

Contract
========
This probe is **zero-side-effect and token-blind**:

* It never opens/closes the bridge and never writes any ``mcp*`` optionVar.
* It never reads, derives, or echoes the bridge token.  ``mcpBridge`` is
  called **only** with ``query=True``; the token flags (``showToken``,
  ``copyToken``, ``copyJsonEntry``, ``showJsonEntry``, ``prepareToken``,
  ``regenerateToken``, ``resetToken``, ``holdToken``, ``restoreToken``,
  ``applyToken``) and the ``mcpBridgeSavedToken`` optionVar are never
  touched.
* It never monkey-patches Autodesk's Python modules or MEL procs
  (``mcpSetBridgeEnabled``, ``mcpUpdateStatusLineButton``, ``adpAssistant``…).

On Maya 2020–2026 the commands do not exist; the probe degrades to
``unsupported`` silently (debug-level log only) instead of raising.

Threading
=========
``maya.cmds`` is main-thread-only.  Off the main thread the probe returns a
``unknown`` state without issuing any command, so callers (heartbeats,
registries) can invoke it unconditionally.

See ``docs/guide/maya-2027-native-mcp.md`` for the operator guide.
"""

from __future__ import annotations

# Import built-in modules
import logging
import os
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Mapping, Optional, Tuple

logger = logging.getLogger(__name__)

__all__ = [
    "ASSISTANT_DISABLED",
    "ASSISTANT_ENABLED",
    "ASSISTANT_UNSUPPORTED",
    "BRIDGE_FORCED_OFF",
    "BRIDGE_SERVING",
    "BRIDGE_STOPPED",
    "BRIDGE_UNKNOWN",
    "BRIDGE_UNSUPPORTED",
    "ENV_LEVEL_ASSISTANT",
    "ENV_LEVEL_BRIDGE",
    "NativeMcpState",
    "is_main_thread",
    "native_bridge_available",
    "probe_native_mcp_bridge",
]

# Environment overrides documented by Autodesk.
ENV_LEVEL_BRIDGE = "ADSK_MAYA_MCP_LEVEL_BRIDGE"
ENV_LEVEL_ASSISTANT = "ADSK_MAYA_MCP_LEVEL_ASSISTANT"

BRIDGE_SERVING = "serving"
BRIDGE_STOPPED = "stopped"
BRIDGE_FORCED_OFF = "forced_off"
BRIDGE_UNSUPPORTED = "unsupported"
BRIDGE_UNKNOWN = "unknown"

ASSISTANT_ENABLED = "enabled"
ASSISTANT_DISABLED = "disabled"
ASSISTANT_UNSUPPORTED = "unsupported"

_BRIDGE_COMMAND = "mcpBridge"
_INIT_COMMAND = "initializeMCP"
_ASSISTANT_COMMAND = "adpAssistant"

# Autodesk's defaults when the optionVar has not been written yet.
_DEFAULT_PORT_RANGE = (27210, 27219)

# OptionVars we are allowed to read.  ``mcpBridgeSavedToken`` is deliberately
# absent: the token is not part of this probe's contract.
_BRIDGE_APPLIED_LEVEL = "mcpBridgeAppliedToolLevel"
_BRIDGE_CONFIGURED_LEVEL = "mcpBridgeToolLevel"
_BRIDGE_PORT_START = "mcpBridgePortRangeStart"
_BRIDGE_PORT_END = "mcpBridgePortRangeEnd"
_BRIDGE_TOKEN_MODE = "mcpBridgeTokenMode"
_ASSISTANT_SERVER_ENABLED = "mcpServerEnabled"

_LEVEL_READ_ONLY = "read_only"
_LEVEL_READ_WRITE = "read_write"
_LEVEL_READ_ONLY_CODE = 1
_LEVEL_READ_WRITE_CODE = 2

_TOKEN_MODE_PER_OPEN = "per_open"
_TOKEN_MODE_PERSISTENT = "persistent"

#: Marker for "the optionVar does not exist", distinct from an unparsable value.
_MISSING = object()

_probe_seq_lock = threading.Lock()
_probe_seq = 0


def next_probe_seq() -> int:
    """Return the next process-local probe sequence number."""
    global _probe_seq
    with _probe_seq_lock:
        _probe_seq += 1
        return _probe_seq


# ``ADSK_MAYA_MCP_LEVEL_ASSISTANT`` → Assistant state, from Maya's own
# ``prefsUpdateAssistant`` (0 off; 1/2/3 keep the server enabled).
_ASSISTANT_LEVEL_STATE = {
    0: "disabled",
    1: "enabled",
    2: "enabled",
    3: "enabled",
}


@dataclass(frozen=True)
class NativeMcpState:
    """Immutable snapshot of Maya's native MCP services.

    ``bridge`` / ``assistant`` carry the values written into the
    ``native_mcp_*`` registry contract.  ``to_dict`` / ``metadata`` are the
    two serialisation surfaces: the former is the typed-tool payload, the
    latter is exactly the registry metadata contract consumed by
    ``dcc-mcp-core``.
    """

    supported: bool
    bridge: str
    assistant: str
    probed_at_unix: int
    #: Process-local monotonic probe sequence; higher means "sampled later".
    probe_seq: int = 0
    bridge_port: Optional[int] = None
    bridge_url: Optional[str] = None
    applied_tool_level: Optional[str] = None
    configured_tool_level: Optional[str] = None
    port_range: Optional[Tuple[Optional[int], Optional[int]]] = None
    token_mode: Optional[str] = None
    bridge_override: Optional["EnvOverride"] = None
    assistant_override: Optional["EnvOverride"] = None
    version: Optional[str] = None
    error: Optional[str] = None
    extra: Mapping[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------ API

    def metadata(self) -> Dict[str, str]:
        """Return the ``native_mcp_*`` registry metadata contract.

        Keys and values are fixed by the cross-repo contract:

        =========================================  ======================================
        key                                        value
        =========================================  ======================================
        ``native_mcp_bridge``                      serving | stopped | forced_off | unsupported | unknown
        ``native_mcp_bridge_url``                  ``http://127.0.0.1:<port>/mcp`` (serving only)
        ``native_mcp_bridge_tool_level``           read_only | read_write
        ``native_mcp_bridge_token_mode``           per_open | persistent
        ``native_mcp_bridge_probed_at_unix``       seconds since epoch (string)
        ``native_mcp_assistant``                   enabled | disabled | unsupported
        =========================================  ======================================

        Keys with no meaningful value are omitted; the payload never contains
        the token or anything derived from it.
        """
        payload: Dict[str, str] = {
            "native_mcp_bridge": self.bridge,
            "native_mcp_bridge_probed_at_unix": str(self.probed_at_unix),
            "native_mcp_assistant": self.assistant,
        }
        if self.bridge == BRIDGE_SERVING and self.bridge_url:
            payload["native_mcp_bridge_url"] = self.bridge_url
        tool_level = self.applied_tool_level or self.configured_tool_level
        if tool_level:
            payload["native_mcp_bridge_tool_level"] = tool_level
        if self.token_mode:
            payload["native_mcp_bridge_token_mode"] = self.token_mode
        return payload

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable payload for the typed diagnostic tool."""
        payload: Dict[str, Any] = {
            "supported": self.supported,
            "maya_version": self.version,
            "probed_at_unix": self.probed_at_unix,
            "bridge": {
                "state": self.bridge,
                "port": self.bridge_port,
                "url": self.bridge_url,
                "tool_level": self.applied_tool_level or self.configured_tool_level,
                "applied_tool_level": self.applied_tool_level,
                "configured_tool_level": self.configured_tool_level,
                "port_range": list(self.port_range) if self.port_range else None,
                "token_mode": self.token_mode,
                "env_override": self.bridge_override.to_dict() if self.bridge_override else None,
            },
            "assistant": {
                "state": self.assistant,
                "env_override": self.assistant_override.to_dict() if self.assistant_override else None,
            },
            "metadata": self.metadata(),
        }
        if self.error:
            payload["error"] = self.error
        return payload


@dataclass(frozen=True)
class EnvOverride:
    """One ``ADSK_MAYA_MCP_LEVEL_*`` override that is currently in effect."""

    variable: str
    value: str

    def to_dict(self) -> Dict[str, str]:
        return {"variable": self.variable, "value": self.value}

    def __str__(self) -> str:  # pragma: no cover - debugging aid
        return "{0}={1}".format(self.variable, self.value)


# ---------------------------------------------------------------------------
# Probe
# ---------------------------------------------------------------------------


def probe_native_mcp_bridge(
    cmds: Optional[Any] = None,
    mel: Optional[Any] = None,
    *,
    now: Optional[Callable[[], float]] = None,
) -> NativeMcpState:
    """Return a zero-side-effect snapshot of Maya's native MCP services.

    ``cmds`` / ``mel`` are injected for tests; production lazily imports
    ``maya.cmds`` / ``maya.mel``.  Passing ``None`` explicitly (e.g. when
    Maya is unavailable) forces the ``unsupported`` path.
    """
    clock = now or time.time
    probed_at = int(clock())

    bridge_override = _resolve_env_level(ENV_LEVEL_BRIDGE)
    assistant_override = _resolve_env_level(ENV_LEVEL_ASSISTANT)

    if not is_main_thread():
        logger.debug("native MCP bridge probe skipped off the main thread")
        return NativeMcpState(
            supported=True,
            bridge=BRIDGE_UNKNOWN,
            assistant=ASSISTANT_UNSUPPORTED,
            probed_at_unix=probed_at,
            probe_seq=next_probe_seq(),
            bridge_override=bridge_override,
            assistant_override=assistant_override,
        )

    cmds_module, mel_module = _resolve_host(cmds, mel)
    if cmds_module is None:
        return NativeMcpState(
            supported=False,
            bridge=BRIDGE_UNSUPPORTED,
            assistant=ASSISTANT_UNSUPPORTED,
            probed_at_unix=probed_at,
            probe_seq=next_probe_seq(),
            bridge_override=bridge_override,
            assistant_override=assistant_override,
        )

    commands = _detect_commands(mel_module, cmds_module)
    if not commands["bridge"]:
        return NativeMcpState(
            supported=False,
            bridge=BRIDGE_UNSUPPORTED,
            assistant=ASSISTANT_UNSUPPORTED,
            probed_at_unix=probed_at,
            probe_seq=next_probe_seq(),
            bridge_override=bridge_override,
            assistant_override=assistant_override,
        )

    version = _read_maya_version(cmds_module)
    assistant = _resolve_assistant(cmds_module, commands["assistant"], assistant_override)

    if bridge_override is not None and bridge_override.value == "0":
        return NativeMcpState(
            supported=True,
            bridge=BRIDGE_FORCED_OFF,
            assistant=assistant,
            probed_at_unix=probed_at,
            probe_seq=next_probe_seq(),
            bridge_override=bridge_override,
            assistant_override=assistant_override,
            version=version,
        )

    try:
        port = _query_bridge_port(cmds_module)
    except Exception as exc:  # noqa: BLE001 - probe must never raise
        logger.debug("native MCP bridge query failed: %s", exc)
        return NativeMcpState(
            supported=True,
            bridge=BRIDGE_UNKNOWN,
            assistant=assistant,
            probed_at_unix=probed_at,
            probe_seq=next_probe_seq(),
            bridge_override=bridge_override,
            assistant_override=assistant_override,
            version=version,
            error="bridge_query_failed",
        )

    configured_level = _level_name(_read_option_var(cmds_module, _BRIDGE_CONFIGURED_LEVEL))
    applied_level = _level_name(_read_option_var(cmds_module, _BRIDGE_APPLIED_LEVEL))
    port_range = _read_port_range(cmds_module)
    token_mode = _token_mode_name(_read_option_var(cmds_module, _BRIDGE_TOKEN_MODE))

    if port:
        bridge = BRIDGE_SERVING
        url = "http://127.0.0.1:{0}/mcp".format(int(port))
    else:
        bridge = BRIDGE_STOPPED
        url = None

    return NativeMcpState(
        supported=True,
        bridge=bridge,
        assistant=assistant,
        probed_at_unix=probed_at,
        probe_seq=next_probe_seq(),
        bridge_port=int(port) if port else None,
        bridge_url=url,
        applied_tool_level=applied_level,
        configured_tool_level=configured_level,
        port_range=port_range,
        token_mode=token_mode,
        bridge_override=bridge_override,
        assistant_override=assistant_override,
        version=version,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def is_main_thread() -> bool:
    """Return ``True`` when the caller runs on Maya's main thread.

    Public so tests can pin the off-main-thread path without spawning a real
    worker, and so callers that only want to *skip* the probe can ask first
    instead of receiving an ``unknown`` snapshot.
    """
    try:
        return threading.current_thread() is threading.main_thread()
    except Exception:  # noqa: BLE001 - never let the probe raise
        return False


def native_bridge_available(cmds: Optional[Any] = None, mel: Optional[Any] = None) -> bool:
    """Return whether this Maya ships the ``mcpBridge`` command (2027+).

    Read-only and main-thread-only, like :func:`probe_native_mcp_bridge`;
    returns ``False`` off the main thread or outside Maya.
    """
    if not is_main_thread():
        return False
    cmds_module, mel_module = _resolve_host(cmds, mel)
    if cmds_module is None:
        return False
    return _detect_commands(mel_module, cmds_module)["bridge"]


def _resolve_host(cmds: Optional[Any], mel: Optional[Any]) -> Tuple[Optional[Any], Optional[Any]]:
    """Return ``(cmds, mel)``, importing Maya lazily when not injected."""
    if cmds is not None:
        return cmds, mel
    try:
        import maya.cmds as maya_cmds  # noqa: PLC0415
        import maya.mel as maya_mel  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001 - not running inside Maya
        logger.debug("native MCP bridge probe: Maya unavailable (%s)", exc)
        return None, None
    return maya_cmds, mel if mel is not None else maya_mel


def _detect_commands(mel_module: Optional[Any], cmds_module: Any) -> Dict[str, bool]:
    """Detect the three commands without any side effect.

    ``mel.eval("exists <cmd>")`` is the cheapest reliable check; when MEL is
    unavailable we fall back to ``cmds.help`` which raises for unknown
    commands.  Both are read-only.
    """
    names = {
        "bridge": _BRIDGE_COMMAND,
        "assistant": _ASSISTANT_COMMAND,
        "initialize": _INIT_COMMAND,
    }
    detected = {key: False for key in names}
    if mel_module is not None:
        try:
            for key, command in names.items():
                detected[key] = bool(mel_module.eval("exists {0}".format(command)))
            return detected
        except Exception as exc:  # noqa: BLE001 - fall back to help()
            logger.debug("native MCP command probe via MEL failed: %s", exc)
    for key, command in names.items():
        detected[key] = _command_exists_via_help(cmds_module, command)
    return detected


def _command_exists_via_help(cmds_module: Any, command: str) -> bool:
    helper = getattr(cmds_module, "help", None)
    if helper is None:
        return False
    try:
        helper(command)
        return True
    except Exception:  # noqa: BLE001 - unknown command raises
        return False


def _query_bridge_port(cmds_module: Any) -> int:
    """Return ``cmds.mcpBridge(query=True)`` — the only bridge flag we issue."""
    value = cmds_module.mcpBridge(query=True)
    return int(value or 0)


def _read_option_var(cmds_module: Any, name: str) -> Any:
    """Read an integer optionVar only when it exists; else return ``None``."""
    exists = getattr(cmds_module, "optionVar", None)
    if exists is None:
        return None
    try:
        if not cmds_module.optionVar(exists=name):
            return None
        return cmds_module.optionVar(q=name)
    except Exception as exc:  # noqa: BLE001 - optionVars are optional
        logger.debug("native MCP probe: optionVar %s unavailable (%s)", name, exc)
        return None


def _read_port_range(cmds_module: Any) -> Optional[Tuple[Optional[int], Optional[int]]]:
    """Return the bridge port range, with ``None`` for an unreadable endpoint.

    A key that is **absent** falls back to its documented default.  A key that
    exists but cannot be parsed as a TCP port is reported as unknown
    (``None``) rather than taking the probe down or inventing a value.
    """
    start = _read_port_option(cmds_module, _BRIDGE_PORT_START)
    end = _read_port_option(cmds_module, _BRIDGE_PORT_END)
    default_start, default_end = _DEFAULT_PORT_RANGE
    return (
        _resolve_port_endpoint(start, default_start),
        _resolve_port_endpoint(end, default_end),
    )


def _read_port_option(cmds_module: Any, name: str) -> Any:
    """Return the raw optionVar value, or :data:`_MISSING` when it is absent.

    Confirmed absence is ``_MISSING`` (the documented default applies).  A read
    that raises *after* the key was found is ``None`` (unknown), so a transient
    read failure is never misreported as the default.
    """
    reader = getattr(cmds_module, "optionVar", None)
    if reader is None:
        return _MISSING
    try:
        if not reader(exists=name):
            return _MISSING
    except Exception as exc:  # noqa: BLE001 - optionVars are optional
        logger.debug("native MCP probe: optionVar %s unavailable (%s)", name, exc)
        return _MISSING
    try:
        return reader(q=name)
    except Exception as exc:  # noqa: BLE001 - present but unreadable
        logger.debug("native MCP probe: optionVar %s unreadable (%s)", name, exc)
        return None


def _resolve_port_endpoint(value: Any, default: int) -> Optional[int]:
    """Absent → documented default; present but unusable → unknown (``None``)."""
    return default if value is _MISSING else _to_port(value)


def _to_port(value: Any) -> Optional[int]:
    """Coerce a stored port optionVar; ``None`` when absent or corrupt."""
    if value is None:
        return None
    if isinstance(value, float) and not value.is_integer():
        return None
    try:
        port = int(value)
    except (TypeError, ValueError):
        logger.debug("native MCP probe: unreadable port optionVar value %r", value)
        return None
    return port if 0 < port <= 65535 else None


def _to_flag(value: Any, fallback: bool) -> bool:
    """Coerce a stored boolean optionVar; non-numeric values keep ``fallback``."""
    try:
        return bool(int(value))
    except (TypeError, ValueError):
        return fallback


def _resolve_assistant(
    cmds_module: Any,
    assistant_supported: bool,
    override: Optional[EnvOverride],
) -> str:
    """Resolve Assistant state.

    ``ADSK_MAYA_MCP_LEVEL_ASSISTANT`` semantics come from Maya's own
    ``prefsUpdateAssistant`` in ``scripts/startup/updatePrefWndUI.mel``:
    "Levels: 0 off, 1 read-only, 2 and 3 read-only plus scripting", applied
    as ``serverEnabled = (level >= 1)``. When the variable is set it wins
    over ``mcpServerEnabled``; an invalid value is ignored.
    """
    if not assistant_supported:
        return ASSISTANT_UNSUPPORTED
    if override is not None:
        return _ASSISTANT_LEVEL_STATE.get(int(override.value), ASSISTANT_ENABLED)
    enabled = _read_option_var(cmds_module, _ASSISTANT_SERVER_ENABLED)
    if enabled is None:
        # Autodesk's documented default for ``mcpServerEnabled`` is true.
        return ASSISTANT_ENABLED
    return ASSISTANT_ENABLED if _to_flag(enabled, True) else ASSISTANT_DISABLED


def _read_maya_version(cmds_module: Any) -> Optional[str]:
    about = getattr(cmds_module, "about", None)
    if about is None:
        return None
    try:
        return str(about(version=True))
    except Exception:  # noqa: BLE001
        return None


def _level_name(code: Any) -> Optional[str]:
    try:
        value = int(code)
    except (TypeError, ValueError):
        return None
    if value == _LEVEL_READ_ONLY_CODE:
        return _LEVEL_READ_ONLY
    if value == _LEVEL_READ_WRITE_CODE:
        return _LEVEL_READ_WRITE
    return None


def _token_mode_name(code: Any) -> Optional[str]:
    try:
        value = int(code)
    except (TypeError, ValueError):
        return None
    if value == 1:
        return _TOKEN_MODE_PER_OPEN
    if value == 2:
        return _TOKEN_MODE_PERSISTENT
    return None


def _resolve_env_level(name: str) -> Optional[EnvOverride]:
    """Return the env override when it matches Autodesk's ``^[0-3]$`` rule."""
    raw = os.environ.get(name)
    if raw is None:
        return None
    value = raw.strip()
    if len(value) == 1 and value in "0123":
        return EnvOverride(variable=name, value=value)
    return None
