"""Shared test fixtures and helpers for dcc-mcp-maya tests.

Provides:
- ``load_skill_script(skill_dir, script_name)`` — load a skill script by path
- ``make_mock_maya(cmds_attrs, mel_attrs)`` — build a (mock_maya, mock_cmds, mock_mel) triple
- ``wire_named_undo_queue(cmds)`` — give a mock a realistic named undo queue (issue #607)
- ``mock_maya_modules`` — autouse fixture for server tests
- ``load_and_call(rel_path, mock_cmds, func_name, **kwargs)`` — load + call with mock active
- ``load_and_call_with_mel(rel_path, mock_cmds, mock_mel, **kwargs)`` — like load_and_call but also patches maya.mel
- ``gateway_client`` — GatewayTestClient for multi-instance testing
- ``temp_registry_dir`` — temp directory for FileRegistry
- ``maya_instance_manager`` — MayaInstanceManager for launching instances
- ``isolated_dcc_state_dirs`` — session-wide autouse isolation of DCC state/DB dirs
"""

# Import future modules
from __future__ import annotations

# Import built-in modules
import importlib.util
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from unittest.mock import MagicMock, patch

import pytest

# Env vars that otherwise resolve to machine-global user directories (and can
# therefore collide with a running gateway/buddy process or another server in
# the same pytest process). Every one is redirected to a session temp tree by
# ``isolated_dcc_state_dirs`` below. Keep this list in sync with that fixture.
ISOLATED_STATE_ENV_KEYS = (
    "DCC_MCP_LOG_DIR",
    "DCC_MCP_REGISTRY_DIR",
    "DCC_MCP_CHECKPOINT_DIR",
    "DCC_MCP_ETC_DIR",
    "DCC_MCP_GATEWAY_ADMIN_DB",
    "DCC_MCP_MAYA_JOB_STORAGE",
    "DCC_MCP_JOB_STORAGE_PATH",
    "DCC_MCP_DISABLE_JOB_PERSISTENCE",
)


@pytest.fixture(scope="session", autouse=True)
def isolated_dcc_state_dirs(tmp_path_factory):
    """Keep every machine-global DCC-MCP state/database path inside pytest's temp tree.

    A ``MayaMcpServer`` built without an explicit ``job_storage_path`` otherwise
    resolves to ``<user data dir>/dcc-mcp-maya/jobs.db`` (adapter default) or
    ``<user log dir>/dcc-mcp-maya-<pid>-jobs.db`` (core default). The native
    backend takes an *exclusive* OS-level lease on that file, so a running
    gateway/buddy — or a second in-process server started while a module-scoped
    fixture still holds its server — makes startup fail with
    ``RuntimeError: job persistence unavailable (ownership); refusing to start
    with in-memory history``. On a busy developer machine that surfaces as
    dozens of unrelated test failures.

    Redirecting the state/log/registry/checkpoint/config directories to a
    session temp tree removes the shared-global-path hazard, and setting
    ``DCC_MCP_DISABLE_JOB_PERSISTENCE=1`` drops the exclusive lease altogether
    (the same hermetic contract CI declares in ``ci.yml``). Tests that must
    exercise path resolution itself override these vars locally with
    ``monkeypatch``; the session values are restored on teardown.

    Yields a mapping of env var name -> value applied for the session.
    """
    root = tmp_path_factory.mktemp("dcc-mcp-state")
    log_dir = root / "log"
    registry_dir = root / "registry"
    checkpoint_dir = root / "checkpoints"
    etc_dir = root / "etc"
    for path in (log_dir, registry_dir, checkpoint_dir, etc_dir):
        path.mkdir(parents=True, exist_ok=True)
    job_db = root / "dcc-mcp-maya-jobs.db"

    overrides = {
        "DCC_MCP_LOG_DIR": str(log_dir),
        "DCC_MCP_REGISTRY_DIR": str(registry_dir),
        "DCC_MCP_CHECKPOINT_DIR": str(checkpoint_dir),
        "DCC_MCP_ETC_DIR": str(etc_dir),
        "DCC_MCP_GATEWAY_ADMIN_DB": str(root / "gateway_admin.db"),
        "DCC_MCP_MAYA_JOB_STORAGE": str(job_db),
        "DCC_MCP_JOB_STORAGE_PATH": str(job_db),
        "DCC_MCP_DISABLE_JOB_PERSISTENCE": "1",
    }
    originals = {key: os.environ.get(key) for key in overrides}
    for key, value in overrides.items():
        os.environ[key] = value
    try:
        yield dict(overrides)
    finally:
        for key, value in originals.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


@pytest.fixture
def watchdog_qt(monkeypatch):
    """Model Qt single-shot delivery, including an already queued late timeout."""
    from types import ModuleType, SimpleNamespace

    timers = []

    class Timer:
        def __init__(self, parent):
            self.active = self.deleted = False
            self.stop_error = None
            self.timeout = SimpleNamespace(connect=lambda callback: setattr(self, "callback", callback))
            timers.append(self)

        def setSingleShot(self, value):
            self.single_shot = value

        def start(self, interval):
            self.interval = interval
            self.active = True

        def stop(self):
            if self.stop_error:
                raise self.stop_error
            self.active = False

        def deleteLater(self):
            self.deleted = True

        def fire(self):
            self.active = False
            self.callback()

    core = ModuleType("PySide6.QtCore")
    core.QCoreApplication = SimpleNamespace(instance=lambda: object())
    core.QTimer = Timer
    package = ModuleType("PySide6")
    package.QtCore = core
    monkeypatch.setitem(sys.modules, "PySide6", package)
    monkeypatch.setitem(sys.modules, "PySide6.QtCore", core)
    return timers


SKILLS_ROOT = Path(__file__).parent.parent / "src" / "dcc_mcp_maya" / "skills"

_MOD_COUNTER = [0]


def load_skill_script(skill_dir: str, script_name: str):
    """Load a skill script module by path.

    Uses a unique module name per call to avoid module cache collisions
    when the same script is loaded multiple times in a test session.

    Args:
        skill_dir: Directory name under ``skills/`` (may contain hyphens).
        script_name: Script stem name (without ``.py`` extension).

    Returns:
        The loaded module object.
    """
    _MOD_COUNTER[0] += 1
    script_path = SKILLS_ROOT / skill_dir / "scripts" / "{}.py".format(script_name)
    module_name = "skill_{}_{}_{}".format(skill_dir.replace("-", "_"), script_name, _MOD_COUNTER[0])
    spec = importlib.util.spec_from_file_location(module_name, str(script_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def make_mock_maya(
    cmds_attrs: Optional[Dict] = None,
    mel_attrs: Optional[Dict] = None,
) -> Tuple[MagicMock, MagicMock, MagicMock]:
    """Return ``(mock_maya, mock_cmds, mock_mel)`` with ``.cmds`` and ``.mel`` wired.

    Args:
        cmds_attrs: Optional dict of attribute name → return value to set on
            ``mock_cmds`` (e.g. ``{"objExists": MagicMock(return_value=True)}``).
        mel_attrs: Optional dict of attribute name → return value to set on
            ``mock_mel``.

    Returns:
        Tuple of ``(mock_maya, mock_cmds, mock_mel)``.
    """
    mock_cmds = MagicMock()
    mock_mel = MagicMock()
    mock_maya = MagicMock()
    mock_maya.cmds = mock_cmds
    mock_maya.mel = mock_mel
    if cmds_attrs:
        for k, v in cmds_attrs.items():
            setattr(mock_cmds, k, v)
    if mel_attrs:
        for k, v in mel_attrs.items():
            setattr(mock_mel, k, v)
    return mock_maya, mock_cmds, mock_mel


def wire_named_undo_queue(cmds, undo_enabled=True):
    """Give a mock ``cmds`` a realistic, named Maya undo queue (issue #607).

    ``MayaUndoChunk`` proves rollback ownership by reading the top undo item's
    name (``undoInfo(query=True, undoName=True)``) and comparing it to the
    unique chunk name it opened. A legacy double that only sets
    ``undoInfo.return_value = True`` cannot exercise that path: a bool is never
    accepted as ownership proof. This helper wires a small state machine onto
    ``cmds.undoInfo`` — ``openChunk`` records the chunk name, ``closeChunk``
    publishes it as the top undo item, and ``undoName`` queries report it back —
    modelling a host where the tool's own, non-empty chunk is provably on the
    undo stack.

    Use it for tests that exercise a real rollback after undoable writes. For
    empty-chunk, nested or interleaved-foreign-edit scenarios, use the fuller
    ``FakeUndoQueue`` model in ``test_undo_chunk_ownership.py`` instead.

    Returns the same mock, for convenient chaining.
    """
    state = {"open": None, "top": None}

    def _undo_info(**kwargs):
        if kwargs.get("query") and kwargs.get("state"):
            return undo_enabled
        if kwargs.get("query") and kwargs.get("undoName"):
            return state["top"]
        if kwargs.get("openChunk"):
            state["open"] = kwargs.get("chunkName")
            return None
        if kwargs.get("closeChunk"):
            if state["open"] is not None:
                state["top"] = state["open"]
                state["open"] = None
            return None
        return None

    cmds.undoInfo.side_effect = _undo_info
    return cmds


_LOAD_COUNTER = [0]


def load_and_call(rel_path: str, mock_cmds: MagicMock, func_name: str = "main", **kwargs) -> Any:
    """Load a skill script and call a function with the Maya mock active throughout.

    This helper ensures the ``maya`` / ``maya.cmds`` mock is patched both during
    module *loading* and function *execution*, which is required for scripts that
    do ``import maya.cmds as cmds`` at the top level of the function body.

    Args:
        rel_path: Path relative to the ``skills/`` root, e.g.
            ``"maya-scene/scripts/create_object.py"``.
        mock_cmds: The :class:`~unittest.mock.MagicMock` to use as ``maya.cmds``.
        func_name: Name of the callable to invoke (default: ``"main"``).
        **kwargs: Keyword arguments forwarded to the callable.

    Returns:
        Whatever the skill function returns (typically an ToolResult dict).
    """
    _LOAD_COUNTER[0] += 1
    mock_maya = MagicMock()
    mock_maya.cmds = mock_cmds

    fpath = SKILLS_ROOT / rel_path
    mod_name = "skill_lac_{}_{}".format(fpath.stem, _LOAD_COUNTER[0])
    spec = importlib.util.spec_from_file_location(mod_name, str(fpath))
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"maya": mock_maya, "maya.cmds": mock_cmds}):
        spec.loader.exec_module(mod)
        fn = getattr(mod, func_name)
        return fn(**kwargs)


def load_and_call_with_mel(
    rel_path: str,
    mock_cmds: MagicMock,
    mock_mel: Optional[MagicMock] = None,
    func_name: str = "main",
    **kwargs,
) -> Any:
    """Load a skill script and call a function with maya.cmds AND maya.mel mocked.

    Extends :func:`load_and_call` for scripts that also ``import maya.mel as mel``
    inside the function body.

    Args:
        rel_path: Path relative to the ``skills/`` root.
        mock_cmds: The :class:`~unittest.mock.MagicMock` to use as ``maya.cmds``.
        mock_mel: Optional mock for ``maya.mel``; a new :class:`MagicMock` is
            created if not provided.
        func_name: Name of the callable to invoke (default: ``"main"``).
        **kwargs: Keyword arguments forwarded to the callable.

    Returns:
        Whatever the skill function returns (typically an ToolResult dict).
    """
    _LOAD_COUNTER[0] += 1
    if mock_mel is None:
        mock_mel = MagicMock()
    mock_maya = MagicMock()
    mock_maya.cmds = mock_cmds
    mock_maya.mel = mock_mel

    fpath = SKILLS_ROOT / rel_path
    mod_name = "skill_lacm_{}_{}".format(fpath.stem, _LOAD_COUNTER[0])
    spec = importlib.util.spec_from_file_location(mod_name, str(fpath))
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(
        sys.modules,
        {
            "maya": mock_maya,
            "maya.cmds": mock_cmds,
            "maya.mel": mock_mel,
        },
    ):
        spec.loader.exec_module(mod)
        fn = getattr(mod, func_name)
        return fn(**kwargs)


# ──────────────────────────────────────────────────────────────────────────
# Multi-Instance Gateway Testing Fixtures
# ──────────────────────────────────────────────────────────────────────────


class GatewayTestClient:
    """HTTP client for gateway interaction and assertions."""

    def __init__(self, gateway_url: str, timeout: int = 10):
        """Initialize gateway test client."""
        import requests  # noqa: PLC0415 — lazy import to avoid top-level dep in E2E

        self.gateway_url = gateway_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()

    def health_check(self) -> bool:
        """Check if gateway is healthy."""
        try:
            resp = self.session.get(f"{self.gateway_url}/health", timeout=self.timeout)
            return resp.status_code == 200
        except Exception:
            return False

    def list_instances(self, dcc_type: str = "maya"):
        """Get list of registered instances."""
        try:
            # Try to call gateway tool
            resp = self.session.post(
                f"{self.gateway_url}/mcp/tools/call",
                json={"name": "list_instances", "arguments": {"dcc_type": dcc_type}},
                timeout=self.timeout,
            )
            data = resp.json()
            if isinstance(data, dict) and "instances" in data:
                return data["instances"]
            elif isinstance(data, list):
                return data
            return []
        except Exception:
            return []

    def find_gateway_instance(self) -> Optional[str]:
        """Find which instance is the current gateway."""
        try:
            resp = self.session.post(
                f"{self.gateway_url}/mcp/tools/call",
                json={"name": "get_gateway_info", "arguments": {}},
                timeout=self.timeout,
            )
            data = resp.json()
            if isinstance(data, dict):
                return data.get("gateway_instance_id")
        except Exception:
            pass
        return None

    def wait_for_gateway(self, max_retries: int = 30, retry_delay: float = 1.0) -> bool:
        """Wait for gateway to become available."""
        for _ in range(max_retries):
            if self.health_check():
                return True
            time.sleep(retry_delay)
        return False

    def wait_for_instance_count(
        self,
        expected_count: int,
        dcc_type: str = "maya",
        max_retries: int = 20,
        retry_delay: float = 0.5,
    ) -> bool:
        """Wait for expected number of instances to register."""
        for _ in range(max_retries):
            instances = self.list_instances(dcc_type)
            if len(instances) >= expected_count:
                return True
            time.sleep(retry_delay)
        return False


@pytest.fixture
def gateway_client() -> GatewayTestClient:
    """Fixture providing a gateway test client."""
    return GatewayTestClient("http://127.0.0.1:9765")


@pytest.fixture
def temp_registry_dir(tmp_path):
    """Fixture providing a temporary directory for FileRegistry."""
    registry_dir = tmp_path / "registry"
    registry_dir.mkdir()
    return str(registry_dir)


@pytest.fixture
def maya_instance_manager(temp_registry_dir):
    """Fixture providing a Maya instance manager (local or Docker).

    Automatically selects appropriate manager based on environment:
    - If DCC_MCP_FORCE_DOCKER=1, uses Docker
    - If Docker available with images, prefers Docker
    - Otherwise falls back to local mayapy
    - Skips tests if neither is available
    """
    try:
        from fixtures.instance_factory import get_instance_manager
    except ImportError:
        pytest.skip("instance_factory not available")

    try:
        # Try to get an appropriate instance manager
        manager = get_instance_manager(gateway_port=9765, registry_dir=temp_registry_dir)
        yield manager
        manager.cleanup()
    except RuntimeError as exc:
        pytest.skip(f"No suitable instance manager available: {exc}")
