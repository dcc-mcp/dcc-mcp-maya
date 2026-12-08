"""Verify the test session isolates machine-global DCC state directories.

Regression guard for the ``job persistence unavailable (ownership)`` storm:
without the autouse session fixture in ``tests/conftest.py``, unit tests that
build a ``MayaMcpServer`` fall back to per-user global state/DB paths and take
an exclusive native lease on a shared ``jobs.db``. On a workstation with a
running gateway/buddy, or with two servers alive in one pytest process, startup
then fails closed. These tests pin the isolation contract so it cannot silently
disappear when fixtures are reorganised.
"""

from __future__ import annotations

import os

from tests.conftest import ISOLATED_STATE_ENV_KEYS


def test_all_state_env_keys_are_isolated():
    """Every machine-global state/DB env var must be set during the session."""
    for key in ISOLATED_STATE_ENV_KEYS:
        assert os.environ.get(key), "%s must be set during tests" % key


def test_job_persistence_is_disabled_during_the_test_session():
    """The native exclusive lease must not be taken on a shared jobs.db."""
    assert os.environ.get("DCC_MCP_DISABLE_JOB_PERSISTENCE") == "1"


def test_state_dirs_share_one_session_temp_tree():
    """Isolated directories must share one pytest temp root, not a home dir."""
    log_dir = os.environ["DCC_MCP_LOG_DIR"]
    registry_dir = os.environ["DCC_MCP_REGISTRY_DIR"]
    checkpoint_dir = os.environ["DCC_MCP_CHECKPOINT_DIR"]
    # All three are siblings under the same session temp root.
    assert os.path.dirname(log_dir) == os.path.dirname(registry_dir)
    assert os.path.dirname(log_dir) == os.path.dirname(checkpoint_dir)
    # The job databases live in that same tree, never in a per-user data dir.
    assert os.path.dirname(os.environ["DCC_MCP_MAYA_JOB_STORAGE"]) == os.path.dirname(log_dir)
