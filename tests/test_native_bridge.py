"""Unit tests for :mod:`dcc_mcp_maya._native_bridge` (Maya 2027 native MCP).

Every probe is exercised against a duck-typed fake ``cmds``/``mel`` pair so
the suite runs without Maya.  The hard contract verified here is that the
adapter **never** reads or derives the native bridge token: the fake raises
for every token-related flag and optionVar, so any stray access fails loudly.
"""

from __future__ import annotations

import pytest

from dcc_mcp_maya import _native_bridge

_TOKEN_FLAGS = (
    "showToken",
    "copyToken",
    "copyJsonEntry",
    "showJsonEntry",
    "prepareToken",
    "regenerateToken",
    "resetToken",
    "holdToken",
    "restoreToken",
    "applyToken",
)

_TOKEN_OPTION_VARS = ("mcpBridgeSavedToken",)


class _ForbiddenTokenAccess(AssertionError):
    pass


def _guard(name):
    raise _ForbiddenTokenAccess("probe must never touch token surface: {0}".format(name))


class FakeCmds(object):
    """Minimal ``maya.cmds`` stand-in with token access hard-failed."""

    def __init__(
        self,
        *,
        bridge_port=0,
        option_vars=None,
        help_text=None,
        raise_for=(),
    ):
        self.bridge_port = bridge_port
        self.option_vars = dict(option_vars or {})
        self.help_text = help_text or "mcpBridge [flags]"
        self.raise_for = set(raise_for)
        self.calls = []

    def mcpBridge(self, **kwargs):
        self.calls.append(("mcpBridge", dict(kwargs)))
        for flag in kwargs:
            if flag in _TOKEN_FLAGS:
                _guard("mcpBridge -{0}".format(flag))
        if "mcpBridge" in self.raise_for:
            raise RuntimeError("mcpBridge exploded")
        if kwargs.get("query"):
            return self.bridge_port
        raise AssertionError("probe issued non-query mcpBridge flags: {0}".format(kwargs))

    def optionVar(self, **kwargs):
        self.calls.append(("optionVar", dict(kwargs)))
        if "exists" in kwargs:
            return kwargs["exists"] in self.option_vars
        if "q" in kwargs:
            name = kwargs["q"]
            if name in _TOKEN_OPTION_VARS:
                _guard("optionVar {0}".format(name))
            return self.option_vars.get(name, 0)
        raise AssertionError("probe issued write/unknown optionVar flags: {0}".format(kwargs))

    def help(self, command, **kwargs):  # noqa: A003 - mirrors maya.cmds
        self.calls.append(("help", {"command": command}))
        if command in self.raise_for:
            raise RuntimeError("help failed")
        return self.help_text


class FakeMel(object):
    def __init__(self, existing=(), raise_for=()):
        self.existing = set(existing)
        self.raise_for = set(raise_for)
        self.evaluated = []

    def eval(self, expression):  # noqa: A003 - mirrors maya.mel
        self.evaluated.append(expression)
        if "eval" in self.raise_for:
            raise RuntimeError("mel exploded")
        words = str(expression).split()
        if len(words) == 2 and words[0] == "exists":
            return 1 if words[1] in self.existing else 0
        raise AssertionError("probe evaluated unexpected mel: {0}".format(expression))


_SUPPORTED_MEL = FakeMel(existing=("mcpBridge", "initializeMCP", "adpAssistant"))


def _probe(cmds=None, mel=None, **kwargs):
    return _native_bridge.probe_native_mcp_bridge(
        cmds=cmds if cmds is not None else FakeCmds(), mel=mel if mel is not None else _SUPPORTED_MEL, **kwargs
    )


# ---------------------------------------------------------------------------
# Support detection
# ---------------------------------------------------------------------------


def test_unsupported_when_commands_absent():
    state = _probe(cmds=FakeCmds(), mel=FakeMel(existing=()))
    assert state.supported is False
    assert state.bridge == _native_bridge.BRIDGE_UNSUPPORTED
    assert state.assistant == _native_bridge.ASSISTANT_UNSUPPORTED
    assert state.bridge_url is None
    assert state.bridge_port is None


def test_unsupported_when_only_assistant_present():
    state = _probe(mel=FakeMel(existing=("initializeMCP", "adpAssistant")))
    assert state.supported is False
    assert state.bridge == _native_bridge.BRIDGE_UNSUPPORTED


def test_command_probe_falls_back_to_help_when_mel_fails():
    cmds = FakeCmds()
    state = _probe(cmds=cmds, mel=FakeMel(existing=(), raise_for=("eval",)))
    assert state.supported is True
    assert any(call[0] == "help" for call in cmds.calls)


# ---------------------------------------------------------------------------
# Serving / stopped / forced_off
# ---------------------------------------------------------------------------


def test_serving_reports_url_and_metadata_contract():
    option_vars = {
        "mcpBridgeToolLevel": 2,
        "mcpBridgeAppliedToolLevel": 2,
        "mcpBridgePortRangeStart": 27210,
        "mcpBridgePortRangeEnd": 27219,
        "mcpBridgeTokenMode": 1,
    }
    state = _probe(cmds=FakeCmds(bridge_port=27211, option_vars=option_vars))
    assert state.bridge == _native_bridge.BRIDGE_SERVING
    assert state.bridge_port == 27211
    assert state.bridge_url == "http://127.0.0.1:27211/mcp"
    assert state.applied_tool_level == "read_write"
    assert state.configured_tool_level == "read_write"
    assert state.port_range == (27210, 27219)
    assert state.token_mode == "per_open"

    metadata = state.metadata()
    assert metadata["native_mcp_bridge"] == "serving"
    assert metadata["native_mcp_bridge_url"] == "http://127.0.0.1:27211/mcp"
    assert metadata["native_mcp_bridge_tool_level"] == "read_write"
    assert metadata["native_mcp_bridge_token_mode"] == "per_open"
    assert metadata["native_mcp_bridge_probed_at_unix"].isdigit()
    assert metadata["native_mcp_assistant"] in ("enabled", "disabled", "unsupported")


def test_stopped_bridge_has_no_url():
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars={"mcpBridgeToolLevel": 1}))
    assert state.bridge == _native_bridge.BRIDGE_STOPPED
    assert state.bridge_url is None
    metadata = state.metadata()
    assert metadata["native_mcp_bridge"] == "stopped"
    assert "native_mcp_bridge_url" not in metadata
    assert metadata["native_mcp_bridge_tool_level"] == "read_only"


def test_forced_off_by_bridge_env(monkeypatch):
    monkeypatch.setenv(_native_bridge.ENV_LEVEL_BRIDGE, "0")
    state = _probe(cmds=FakeCmds(bridge_port=27210, option_vars={}))
    assert state.bridge == _native_bridge.BRIDGE_FORCED_OFF
    assert state.bridge_url is None
    assert state.bridge_override.variable == _native_bridge.ENV_LEVEL_BRIDGE
    assert state.bridge_override.value == "0"
    assert state.metadata()["native_mcp_bridge"] == "forced_off"


@pytest.mark.parametrize("raw", ["1", "2", "3", "0"])
def test_bridge_env_override_is_reported(monkeypatch, raw):
    monkeypatch.setenv(_native_bridge.ENV_LEVEL_BRIDGE, raw)
    state = _probe()
    assert state.bridge_override.variable == _native_bridge.ENV_LEVEL_BRIDGE
    assert state.bridge_override.value == raw


def test_invalid_bridge_env_value_is_ignored(monkeypatch):
    monkeypatch.setenv(_native_bridge.ENV_LEVEL_BRIDGE, "9")
    state = _probe()
    assert state.bridge_override is None


def test_assistant_env_override_is_reported(monkeypatch):
    monkeypatch.setenv(_native_bridge.ENV_LEVEL_ASSISTANT, "2")
    state = _probe()
    assert state.assistant_override.variable == _native_bridge.ENV_LEVEL_ASSISTANT
    assert state.assistant_override.value == "2"


def test_assistant_disabled_by_option_var():
    state = _probe(cmds=FakeCmds(option_vars={"mcpServerEnabled": 0}))
    assert state.assistant == _native_bridge.ASSISTANT_DISABLED


def test_assistant_enabled_defaults_true_when_option_var_missing():
    state = _probe(cmds=FakeCmds(option_vars={}))
    assert state.assistant == _native_bridge.ASSISTANT_ENABLED


def test_assistant_override_wins_over_stored_preference(monkeypatch):
    monkeypatch.setenv(_native_bridge.ENV_LEVEL_ASSISTANT, "2")
    state = _probe(cmds=FakeCmds(option_vars={"mcpServerEnabled": 0}))
    assert state.assistant == _native_bridge.ASSISTANT_ENABLED


@pytest.mark.parametrize(
    "level,expected",
    [
        ("0", _native_bridge.ASSISTANT_DISABLED),
        ("1", _native_bridge.ASSISTANT_ENABLED),
        ("2", _native_bridge.ASSISTANT_ENABLED),
        ("3", _native_bridge.ASSISTANT_ENABLED),
    ],
)
@pytest.mark.parametrize("stored", [0, 1])
def test_assistant_levels_match_maya_prefsupdateassistant(monkeypatch, level, expected, stored):
    """Levels come from updatePrefWndUI.mel: 0 off, 1-3 keep the server on."""
    monkeypatch.setenv(_native_bridge.ENV_LEVEL_ASSISTANT, level)
    state = _probe(cmds=FakeCmds(option_vars={"mcpServerEnabled": stored}))
    assert state.assistant == expected


def test_corrupt_port_option_var_is_reported_as_unknown():
    option_vars = {"mcpBridgePortRangeStart": "invalid", "mcpBridgePortRangeEnd": 27219}
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars=option_vars))
    assert state.port_range == (None, 27219)
    assert state.to_dict()["bridge"]["port_range"] == [None, 27219]


@pytest.mark.parametrize("bad", ["abc", "", 0, -1, 70000, 3.5])
def test_every_corrupt_port_endpoint_degrades_to_none(bad):
    """A present-but-unparsable start is unknown; the absent end keeps its default."""
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars={"mcpBridgePortRangeStart": bad}))
    assert state.port_range == (None, _native_bridge._DEFAULT_PORT_RANGE[1])


def test_missing_port_option_vars_report_autodesk_defaults():
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars={}))
    assert state.port_range == _native_bridge._DEFAULT_PORT_RANGE


def test_only_start_set_keeps_documented_end_default():
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars={"mcpBridgePortRangeStart": 28000}))
    assert state.port_range == (28000, _native_bridge._DEFAULT_PORT_RANGE[1])


def test_only_end_set_keeps_documented_start_default():
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars={"mcpBridgePortRangeEnd": 28050}))
    assert state.port_range == (_native_bridge._DEFAULT_PORT_RANGE[0], 28050)


def test_corrupt_end_alone_is_unknown_while_missing_start_uses_default():
    state = _probe(cmds=FakeCmds(bridge_port=0, option_vars={"mcpBridgePortRangeEnd": "oops"}))
    assert state.port_range == (_native_bridge._DEFAULT_PORT_RANGE[0], None)


def test_unreadable_present_option_var_is_unknown_not_default(monkeypatch):
    """A key that exists but raises on read must not be reported as the default."""
    cmds = FakeCmds(bridge_port=0, option_vars={"mcpBridgePortRangeStart": 28000})
    original = cmds.optionVar

    def flaky(**kwargs):
        if kwargs.get("q") == "mcpBridgePortRangeStart":
            raise RuntimeError("read failed")
        return original(**kwargs)

    cmds.optionVar = flaky
    state = _probe(cmds=cmds)
    assert state.port_range == (None, _native_bridge._DEFAULT_PORT_RANGE[1])


def test_corrupt_assistant_flag_keeps_documented_default():
    state = _probe(cmds=FakeCmds(option_vars={"mcpServerEnabled": "invalid"}))
    assert state.assistant == _native_bridge.ASSISTANT_ENABLED


# ---------------------------------------------------------------------------
# Failure paths
# ---------------------------------------------------------------------------


def test_command_raising_degrades_to_unknown():
    state = _probe(cmds=FakeCmds(bridge_port=0, raise_for=("mcpBridge",)))
    assert state.bridge == _native_bridge.BRIDGE_UNKNOWN
    assert state.metadata()["native_mcp_bridge"] == "unknown"


def test_off_main_thread_returns_unknown(monkeypatch):
    monkeypatch.setattr(_native_bridge, "is_main_thread", lambda: False)
    state = _probe()
    assert state.bridge == _native_bridge.BRIDGE_UNKNOWN
    assert state.supported is True


def test_unavailable_maya_is_unsupported():
    state = _native_bridge.probe_native_mcp_bridge(cmds=None, mel=None)
    assert state.supported is False
    assert state.bridge == _native_bridge.BRIDGE_UNSUPPORTED


def test_no_token_surface_is_touched():
    option_vars = {"mcpBridgeSavedToken": "SECRET", "mcpBridgeTokenMode": 2}
    cmds = FakeCmds(bridge_port=27212, option_vars=option_vars)
    state = _probe(cmds=cmds)
    assert state.bridge == _native_bridge.BRIDGE_SERVING
    for name, kwargs in cmds.calls:
        if name == "mcpBridge":
            for flag in kwargs:
                assert flag not in _TOKEN_FLAGS
        if name == "optionVar":
            assert kwargs.get("q") not in _TOKEN_OPTION_VARS
            assert "intVar" not in kwargs and "stringValue" not in kwargs
    for value in state.metadata().values():
        assert "SECRET" not in str(value)


# ---------------------------------------------------------------------------
# Attribute probe (typed tool payload)
# ---------------------------------------------------------------------------


def test_to_dict_is_json_ready():
    import json

    state = _probe(cmds=FakeCmds(bridge_port=27210))
    payload = state.to_dict()
    json.dumps(payload)  # must not raise
    assert payload["bridge"]["state"] == "serving"
    assert payload["bridge"]["url"] == "http://127.0.0.1:27210/mcp"
    assert "token_mode" in payload["bridge"]
    assert "token" not in json.dumps(payload).replace("token_mode", "")


def test_frozen_state_is_immutable():
    state = _probe()
    with pytest.raises(Exception):
        state.bridge = "tampered"


# ---------------------------------------------------------------------------
# Typed MCP tool script
# ---------------------------------------------------------------------------


def _load_tool_script():
    import importlib.util
    from pathlib import Path

    script = (
        Path(__file__).parents[1] / "src" / "dcc_mcp_maya" / "skills" / "maya-dev" / "scripts" / "native_mcp_status.py"
    )
    spec = importlib.util.spec_from_file_location("_native_mcp_status_tool", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_tool_reports_unsupported_without_maya(monkeypatch):
    tool = _load_tool_script()
    monkeypatch.setattr(
        tool._native_bridge,
        "probe_native_mcp_bridge",
        lambda *a, **k: _native_bridge.NativeMcpState(
            supported=False,
            bridge=_native_bridge.BRIDGE_UNSUPPORTED,
            assistant=_native_bridge.ASSISTANT_UNSUPPORTED,
            probed_at_unix=1,
        ),
    )
    result = tool.main()
    assert result["success"] is True
    assert result["context"]["metadata"]["native_mcp_bridge"] == "unsupported"


def test_tool_reports_serving_url(monkeypatch):
    tool = _load_tool_script()
    state = _probe(cmds=FakeCmds(bridge_port=27213))
    monkeypatch.setattr(tool._native_bridge, "probe_native_mcp_bridge", lambda *a, **k: state)
    result = tool.main()
    assert result["success"] is True
    assert "27213" in result["message"]
    assert result["context"]["metadata"]["native_mcp_bridge_url"] == "http://127.0.0.1:27213/mcp"
