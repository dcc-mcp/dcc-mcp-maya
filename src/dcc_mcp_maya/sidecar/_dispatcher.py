"""Maya adapter hooks for core-owned sidecar action dispatch.

``dcc-mcp-core`` owns the DCC-neutral sidecar contract: payload validation,
error envelopes, script-source resolution flow, and result normalization.
Maya keeps only the host-specific hooks:

* locate the currently running :class:`MayaMcpServer`;
* read Maya's action registry shape;
* execute via :func:`dcc_mcp_maya._executor.execute_in_process` so
  ``tools.yaml`` affinity semantics remain unchanged.

Built-in sidecar actions (``load_skill``, ``get_skill_info``, feedback, catalog
reload) are not script-backed actions. They are handled directly in this module
before delegating to ``SidecarActionDispatcher``.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Callable, Mapping, Optional

from dcc_mcp_core.sidecar import SidecarActionDispatcher, SidecarDispatchRequest

logger = logging.getLogger(__name__)

__all__ = ["dispatch_payload"]

# Built-in sidecar actions that are not backed by skill scripts.
# These are handled by calling server methods directly.
_BUILTIN_SIDECAR_ACTIONS = frozenset(
    {"load_skill", "get_skill_info", "dcc_feedback__report", "dcc_admin__reload_skills"}
)
_FEEDBACK_REQUIRED_FIELDS = frozenset({"tool_name", "intent", "blocker", "severity"})
_FEEDBACK_OPTIONAL_FIELDS = frozenset({"attempt", "request_id", "job_id"})
_FEEDBACK_TEXT_LIMITS = {
    "tool_name": 256,
    "intent": 4096,
    "attempt": 4096,
    "blocker": 4096,
    "request_id": 256,
    "job_id": 256,
}
_FEEDBACK_SEVERITIES = frozenset({"blocked", "workaround_found", "suggestion"})


def dispatch_payload(
    payload: Mapping[str, Any] | str,
    *,
    server_lookup: Optional[Callable[[], Any]] = None,
) -> dict[str, Any]:
    """Dispatch a sidecar payload through the shared core helper.

    Built-in actions (``load_skill``, ``get_skill_info``, feedback, catalog
    reload) are handled directly since they are not script-backed actions.
    All other actions delegate to the core ``SidecarActionDispatcher``.

    ``server_lookup`` remains injectable for tests and for the lightweight
    ``qtserver://`` stubs used by transport coverage.
    """
    coerced = _coerce_payload(payload)

    if isinstance(coerced, Mapping):
        action = coerced.get("action")
        if isinstance(action, str) and action in _BUILTIN_SIDECAR_ACTIONS:
            server = (server_lookup or _default_server_lookup)()
            if server is None:
                return _not_running_envelope(action, coerced.get("request_id"))
            return _dispatch_builtin_action(
                action=action,
                args=coerced.get("args", {}) or {},
                server=server,
                request_id=coerced.get("request_id"),
            )

    dispatcher = SidecarActionDispatcher(
        "maya",
        server_provider=server_lookup or _default_server_lookup,
        action_resolver=_resolve_action_source,
        executor=_execute_maya_request,
    )
    return dispatcher.dispatch_payload(coerced)


def _not_running_envelope(action: str, request_id: Any) -> dict[str, Any]:
    """Return a structured ``server-not-running`` envelope for built-in actions."""
    return _error_envelope(
        code="server-not-running",
        message=f"Cannot dispatch built-in sidecar action '{action}': server is not running",
        action=action,
        request_id=request_id,
    )


def _error_envelope(code: str, message: str, **context: Any) -> dict[str, Any]:
    """Build a standard error envelope matching the core sidecar convention."""
    clean = {k: v for k, v in context.items() if v not in (None, "", {})}
    result: dict[str, Any] = {"success": False, "message": message, "error": code}
    if clean:
        result["context"] = clean
    return result


def _dispatch_builtin_action(
    action: str,
    args: Mapping[str, Any],
    server: Any,
    request_id: Any,
) -> dict[str, Any]:
    """Dispatch a built-in sidecar action by calling the server method directly."""
    try:
        if action == "load_skill":
            return _handle_load_skill(args, server, request_id)
        if action == "get_skill_info":
            return _handle_get_skill_info(args, server, request_id)
        if action == "dcc_feedback__report":
            return _handle_feedback_report(args, request_id)
        if action == "dcc_admin__reload_skills":
            return {
                "success": True,
                "reloaded": True,
                "skill_count": int(server.reload_skill_paths()),
                "request_id": request_id or "",
                "action": action,
            }
    except Exception as exc:  # noqa: BLE001
        logger.warning("builtin sidecar action %r failed: %s", action, exc)
        return _error_envelope(
            code="dispatch-failed",
            message=f"Built-in sidecar action '{action}' failed",
            action=action,
            request_id=request_id,
            error_type=type(exc).__name__,
        )
    return _error_envelope(
        code="unknown-action",
        message=f"Unknown built-in sidecar action: {action}",
        action=action,
        request_id=request_id,
    )


def _handle_feedback_report(
    args: Mapping[str, Any],
    request_id: Any,
) -> dict[str, Any]:
    """Use Core's compatibility handler when an older sidecar forwards feedback.

    Current Core sidecars forward this tool directly to the gateway before host
    RPC. This path keeps older sidecars functional without reimplementing Core's
    storage or result-envelope ownership in the Maya adapter.
    """
    normalized = _validate_feedback_args(args, request_id=request_id)
    if isinstance(normalized, dict) and normalized.get("success") is False:
        return normalized

    from dcc_mcp_core import feedback as core_feedback  # noqa: PLC0415

    handler = getattr(core_feedback, "_handle_feedback_report", None)
    if not callable(handler):
        return _error_envelope(
            code="feedback-handler-unavailable",
            message="The installed Core does not expose its feedback compatibility handler",
            action="dcc_feedback__report",
            request_id=request_id,
        )

    payload = json.dumps(normalized, ensure_ascii=False, separators=(",", ":"))
    raw_result = handler(payload)
    result = json.loads(raw_result) if isinstance(raw_result, str) else raw_result
    if not isinstance(result, Mapping):
        return _error_envelope(
            code="dispatch-failed",
            message="Core returned an invalid feedback result",
            action="dcc_feedback__report",
            request_id=request_id,
        )
    enriched = dict(result)
    enriched.setdefault("request_id", request_id or "")
    enriched.setdefault("action", "dcc_feedback__report")
    return enriched


def _validate_feedback_args(args: Any, *, request_id: Any) -> dict[str, Any]:
    if not isinstance(args, Mapping):
        return _feedback_payload_error("invalid-args", request_id=request_id)

    allowed = _FEEDBACK_REQUIRED_FIELDS | _FEEDBACK_OPTIONAL_FIELDS
    unknown = sorted(str(field) for field in args if not isinstance(field, str) or field not in allowed)
    if unknown:
        return _feedback_payload_error("unknown-fields", request_id=request_id, fields=unknown)

    normalized: dict[str, Any] = {}
    for field in sorted(_FEEDBACK_REQUIRED_FIELDS | (set(args) & _FEEDBACK_OPTIONAL_FIELDS)):
        value = args.get(field)
        if not isinstance(value, str) or not value.strip():
            return _feedback_payload_error(f"invalid-{field}", request_id=request_id)
        limit = _FEEDBACK_TEXT_LIMITS.get(field)
        if limit is not None and len(value) > limit:
            return _feedback_payload_error(f"{field}-too-long", request_id=request_id)
        normalized[field] = value

    if normalized["severity"] not in _FEEDBACK_SEVERITIES:
        return _feedback_payload_error("invalid-severity", request_id=request_id)
    return normalized


def _feedback_payload_error(reason: str, *, request_id: Any, **context: Any) -> dict[str, Any]:
    return _error_envelope(
        code="payload-malformed",
        message="Invalid dcc_feedback__report arguments",
        action="dcc_feedback__report",
        request_id=request_id,
        reason=reason,
        **context,
    )


def _registered_tools_for_skill(server: Any, skill_name: str) -> list[str]:
    """Return sorted action names registered for *skill_name*."""
    list_actions = getattr(server, "list_actions", None)
    if not callable(list_actions):
        return []
    try:
        actions = list_actions() or ()
    except Exception:  # noqa: BLE001
        return []
    skill_prefix = "{}__".format(skill_name.replace("-", "_"))
    names: list[str] = []
    for action in actions:
        name = _attr_or_item(action, "name")
        if not isinstance(name, str) or not name:
            continue
        owner = _attr_or_item(action, "skill_name") or _attr_or_item(action, "skill") or ""
        if owner == skill_name or name.startswith(skill_prefix):
            names.append(name)
    return sorted(set(names))


def _handle_load_skill(
    args: Mapping[str, Any],
    server: Any,
    request_id: Any,
) -> dict[str, Any]:
    """Handle ``load_skill`` by calling ``server.load_skill()`` (reloading paths on miss)."""
    skill_name = args.get("skill_name") if isinstance(args, Mapping) else None
    if not isinstance(skill_name, str) or not skill_name.strip():
        return _error_envelope(
            code="payload-malformed",
            message="load_skill requires a non-empty skill_name",
            action="load_skill",
            request_id=request_id,
            reason="missing-skill-name",
        )

    loaded = bool(server.load_skill(skill_name))
    if not loaded:
        reload_paths = getattr(server, "reload_skill_paths", None)
        if callable(reload_paths):
            reload_paths()
            loaded = bool(server.load_skill(skill_name))

    if loaded:
        return {
            "success": True,
            "loaded": True,
            "skill_name": skill_name,
            "registered_tools": _registered_tools_for_skill(server, skill_name),
            "message": f"Skill '{skill_name}' loaded successfully",
            "request_id": request_id or "",
            "action": "load_skill",
        }
    return {
        "success": False,
        "loaded": False,
        "skill_name": skill_name,
        "message": f"Failed to load skill '{skill_name}'",
        "error": "load-skill-failed",
        "request_id": request_id or "",
        "action": "load_skill",
    }


def _handle_get_skill_info(
    args: Mapping[str, Any],
    server: Any,
    request_id: Any,
) -> dict[str, Any]:
    """Handle ``get_skill_info`` by calling ``server.get_skill_info()``."""
    skill_name = args.get("skill_name") if isinstance(args, Mapping) else None
    if not isinstance(skill_name, str) or not skill_name.strip():
        return _error_envelope(
            code="payload-malformed",
            message="get_skill_info requires a non-empty skill_name",
            action="get_skill_info",
            request_id=request_id,
            reason="missing-skill-name",
        )

    info = server.get_skill_info(skill_name)
    return {
        "success": True,
        "skill_name": skill_name,
        "skill_info": str(info) if info is not None else None,
        "message": f"Skill info for '{skill_name}'",
        "request_id": request_id or "",
        "action": "get_skill_info",
    }


def _coerce_payload(payload: Mapping[str, Any] | str) -> Any:
    if isinstance(payload, str):
        try:
            return json.loads(payload)
        except json.JSONDecodeError:
            return payload
    return payload


def _resolve_action_source(action_name: str, *, server: Any, **_: Any) -> Optional[Mapping[str, Any]]:
    try:
        actions = server.list_actions()
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "sidecar dispatch: server.list_actions() raised; treating %r as unknown: %s",
            action_name,
            exc,
        )
        return None

    for action in actions or ():
        if _attr_or_item(action, "name") != action_name:
            continue
        return {
            "source_file": _attr_or_item(action, "source_file"),
            "skill_name": _attr_or_item(action, "skill_name") or _attr_or_item(action, "skill") or "",
            "thread_affinity": _attr_or_item(action, "thread_affinity") or _attr_or_item(action, "affinity") or "",
            "execution": _attr_or_item(action, "execution") or "",
            "timeout_hint_secs": _attr_or_item(action, "timeout_hint_secs"),
        }
    return None


def _execute_maya_request(request: SidecarDispatchRequest) -> Any:
    from dcc_mcp_maya._executor import execute_in_process  # noqa: PLC0415

    result = execute_in_process(
        request.server,
        request.script_path,
        dict(request.args),
        request.action,
    )
    if isinstance(result, Mapping):
        enriched = dict(result)
    else:
        enriched = {"success": True, "data": result}
    enriched.setdefault("request_id", request.request_id or "")
    enriched.setdefault("action", request.action)
    return enriched


def _attr_or_item(obj: Any, key: str) -> Any:
    if hasattr(obj, key):
        return getattr(obj, key)
    if isinstance(obj, Mapping):
        return obj.get(key)
    return None


def _default_server_lookup() -> Any:
    try:
        from dcc_mcp_maya import server as _server_mod  # noqa: PLC0415
    except ImportError:
        return None
    return getattr(_server_mod, "_server_instance", None)
