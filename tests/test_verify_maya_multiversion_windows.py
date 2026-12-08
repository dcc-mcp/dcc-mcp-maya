"""Unit tests for the isolated Windows multi-version Maya acceptance gate."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import verify_maya_multiversion_windows as gate  # noqa: E402


def test_main_records_each_version_failure_and_still_writes_report(tmp_path):
    """A version that raises must not suppress later versions or the receipt."""
    report_path = tmp_path / "report.json"
    seen = []

    def fake_verify(version, **kwargs):
        seen.append(version)
        if version == "2024":
            raise RuntimeError("simulated CLI failure")
        return {
            "maya_version": version,
            "stage": "full_acceptance",
            "passed": True,
        }

    with patch.object(gate, "verify_version", side_effect=fake_verify), patch.object(
        gate.argparse, "ArgumentParser"
    ) as parser_cls:
        parser_cls.return_value.parse_args.return_value = gate.argparse.Namespace(
            required_versions="2024,2025",
            cli_exe="dccmcp",
            pythonpath=tmp_path,
            report_json=report_path,
        )
        result = gate.main([])

    assert seen == ["2024", "2025"]
    assert result == 1
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    assert payload["all_passed"] is False
    assert payload["results"][0]["maya_version"] == "2024"
    assert payload["results"][0]["passed"] is False
    assert "simulated CLI failure" in payload["results"][0]["error"]
    assert payload["results"][1]["maya_version"] == "2025"
    assert payload["results"][1]["passed"] is True


def test_generated_serve_script_disables_gateway(tmp_path):
    """Direct CLI acceptance must not request a fixed, contended gateway port."""
    work_root = tmp_path / "work"
    fake_mayapy = tmp_path / "mayapy.exe"
    fake_mayapy.touch()

    # Let the host probe pass, then stop before any real server/CLI call by
    # making the registry poll time out immediately. Replace the clock on the
    # verification module itself — patching time.monotonic() globally lets any
    # other caller consume the first value and turn the deadline into 145,
    # hanging the poll loop. The first call seeds the deadline (0 + 45); every
    # later call returns a value past it so the loop exits deterministically,
    # regardless of how many times platform code consults the clock.
    class _FakeClock:
        calls = 0

        def monotonic(self) -> float:
            self.calls += 1
            return 0.0 if self.calls == 1 else 100.0

        def sleep(self, _seconds: float) -> None:
            pass

    clock = _FakeClock()
    with patch.object(gate, "find_mayapy", return_value=fake_mayapy), patch.object(
        gate.subprocess, "run"
    ) as run, patch.object(gate.subprocess, "Popen") as popen, patch.object(gate, "time", clock):
        run.return_value.returncode = 0
        run.return_value.stdout = "2025 13 3.11.0"
        popen.return_value.poll.return_value = None
        record = gate.verify_version(
            "2025",
            cli_exe="dccmcp",
            pythonpath=tmp_path,
            work_root=work_root,
        )

    # The poll must exit through the timeout branch, not by finding a registry
    # entry or seeing the server process die.
    assert clock.calls >= 2
    assert record["stage"] == "host_startup_only"
    assert "Timed out waiting for isolated Maya FileRegistry entry" in record["error"]

    serve_text = (work_root / "maya_2025" / "serve.py").read_text(encoding="utf-8")
    # Core 0.22.2 only registers in FileRegistry with a positive gateway port.
    assert "MAYAGATE_GATEWAY_PORT" in serve_text
    assert "gateway_port=0" not in serve_text
    assert "19880" not in serve_text


def test_wrong_maya_version_is_rejected(tmp_path):
    """A stub that reports a different release must not pass a version row."""
    fake_mayapy = tmp_path / "mayapy.exe"
    fake_mayapy.touch()
    with patch.object(gate, "find_mayapy", return_value=fake_mayapy), patch.object(gate.subprocess, "run") as run:
        run.return_value.returncode = 0
        run.return_value.stdout = "2026 13 3.11.0"
        record = gate.verify_version(
            "2027",
            cli_exe="dccmcp",
            pythonpath=tmp_path,
            work_root=tmp_path / "work",
        )

    assert record["stage"] == "version_mismatch"
    assert record["passed"] is False
    assert "2027" in record["error"]
    assert "2026" in record["error"]


def test_require_raises_when_optimizations_disable_assert(tmp_path):
    """Acceptance checks must stay active under python -O."""
    with pytest.raises(RuntimeError, match="missing discovery endpoint"):
        gate._require(False, "missing discovery endpoint")


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
