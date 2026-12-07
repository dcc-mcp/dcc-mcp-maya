"""Unit tests for :mod:`dcc_mcp_maya._native_mcp_watch`.

The watch turns Autodesk's own ``mcp*`` optionVar writes into one deferred
reporter refresh, so the registry row follows the bridge without polling.
"""

from __future__ import annotations

import threading

from dcc_mcp_maya import _native_mcp_watch


class _FakeCmds:
    def __init__(self, refuse=(), fail_kill=()):
        self.jobs = {}
        self.killed = []
        self._next = 100
        self._refuse = set(refuse)
        self._fail_kill = set(fail_kill)

    def scriptJob(self, **kwargs):
        if "kill" in kwargs:
            job_id = kwargs["kill"]
            if job_id in self._fail_kill:
                raise RuntimeError("cannot kill")
            self.jobs.pop(job_id, None)
            self.killed.append(job_id)
            return None
        name, callback = kwargs["optionVarChanged"]
        if name in self._refuse:
            raise RuntimeError("refused")
        self._next += 1
        self.jobs[self._next] = (name, callback)
        return self._next

    def fire(self, name):
        for job_name, callback in list(self.jobs.values()):
            if job_name == name:
                callback()


class _Reporter:
    def __init__(self, enabled=True):
        self.enabled = enabled
        self.refreshes = 0

    def snapshot(self, *, refresh=False):
        assert refresh is True
        self.refreshes += 1


def _watch(cmds=None, reporter=None, available=True):
    queue = []
    watch = _native_mcp_watch.NativeMcpStateWatch(
        reporter or _Reporter(),
        cmds_provider=lambda: cmds,
        defer=queue.append,
        available=lambda: available,
    )
    return watch, queue


def test_install_watches_contract_option_vars_only():
    cmds = _FakeCmds()
    watch, _ = _watch(cmds)

    watch.install()

    names = sorted(name for name, _ in cmds.jobs.values())
    assert names == sorted(_native_mcp_watch.WATCHED_OPTION_VARS)
    assert "mcpBridgeSavedToken" not in names
    assert len(watch.job_ids) == len(_native_mcp_watch.WATCHED_OPTION_VARS)


def test_install_is_noop_before_maya_2027():
    cmds = _FakeCmds()
    watch, _ = _watch(cmds, available=False)

    watch.install()

    assert cmds.jobs == {}


def test_install_is_noop_when_reporting_disabled():
    cmds = _FakeCmds()
    watch, _ = _watch(cmds, reporter=_Reporter(enabled=False))

    watch.install()

    assert cmds.jobs == {}


def test_install_is_idempotent_and_tolerates_refusal():
    cmds = _FakeCmds(refuse={"mcpServerEnabled"})
    watch, _ = _watch(cmds)

    watch.install()
    watch.install()

    assert len(cmds.jobs) == len(_native_mcp_watch.WATCHED_OPTION_VARS) - 1


def test_burst_of_changes_collapses_into_one_deferred_refresh():
    cmds = _FakeCmds()
    reporter = _Reporter()
    watch, queue = _watch(cmds, reporter)
    watch.install()

    cmds.fire("mcpBridgeEnabled")
    cmds.fire("mcpBridgeAppliedToolLevel")
    assert reporter.refreshes == 0
    assert len(queue) == 1

    queue.pop()()
    assert reporter.refreshes == 1

    cmds.fire("mcpBridgeEnabled")
    queue.pop()()
    assert reporter.refreshes == 2


def test_uninstall_kills_jobs_and_stops_refreshing():
    cmds = _FakeCmds()
    reporter = _Reporter()
    watch, queue = _watch(cmds, reporter)
    watch.install()
    cmds.fire("mcpBridgeEnabled")

    watch.uninstall()
    for refresh in queue:
        refresh()

    assert cmds.jobs == {}
    assert reporter.refreshes == 0
    assert watch.job_ids == []


def test_failed_kill_keeps_id_for_retry():
    cmds = _FakeCmds()
    watch, _ = _watch(cmds)
    watch.install()
    stuck = watch.job_ids[0]
    cmds._fail_kill.add(stuck)

    watch.uninstall()

    assert watch.job_ids == [stuck]


def test_off_main_thread_install_is_deferred(monkeypatch):
    scheduled = []
    monkeypatch.setattr(_native_mcp_watch, "run_on_main_thread", lambda fn: scheduled.append(fn) or True)
    cmds = _FakeCmds()
    watch, _ = _watch(cmds)

    worker = threading.Thread(target=watch.install)
    worker.start()
    worker.join()

    assert cmds.jobs == {}
    scheduled.pop()()
    assert len(cmds.jobs) == len(_native_mcp_watch.WATCHED_OPTION_VARS)
