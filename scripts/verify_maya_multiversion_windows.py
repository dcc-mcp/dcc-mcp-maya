"""Isolated Windows multi-version Maya acceptance gate for dcc-mcp-maya."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


def _free_loopback_port() -> int:
    """Reserve a free ephemeral port, avoiding fixed-port cross-version contention."""
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = int(sock.getsockname()[1])
    sock.close()
    return port


DEFAULT_REQUIRED_VERSIONS = ("2024", "2025", "2026", "2027")


def find_mayapy(version: str) -> Optional[Path]:
    """Locate ``mayapy.exe`` for *version* via registry or standard paths."""
    try:
        import winreg  # type: ignore[import-not-found]

        key_path = rf"SOFTWARE\Autodesk\Maya\{version}\Setup\InstallPath"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as key:
            install_dir, _ = winreg.QueryValueEx(key, "MAYA_INSTALL_LOCATION")
            candidate = Path(install_dir) / "bin" / "mayapy.exe"
            if candidate.is_file():
                return candidate
    except OSError:
        pass

    for base in (
        Path(r"C:\Program Files\Autodesk"),
        Path(r"D:\Program Files\Autodesk"),
        Path(r"D:\Program Files (x86)\autodesk"),
    ):
        candidate = base / f"Maya{version}" / "bin" / "mayapy.exe"
        if candidate.is_file():
            return candidate
    return None


def _require(condition: bool, message: str) -> None:
    """Fail acceptance explicitly, even when Python runs with -O."""
    if not condition:
        raise RuntimeError(message)


def _run_cli(
    cli_exe: str,
    args: List[str],
    env: Dict[str, str],
    *,
    expect_ok: bool = True,
) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        [cli_exe, *args],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if expect_ok and proc.returncode != 0:
        raise RuntimeError(
            f"CLI command failed ({proc.returncode}): {cli_exe} {' '.join(args)}\n"
            f"stdout={proc.stdout}\nstderr={proc.stderr}"
        )
    return proc


def verify_version(
    version: str,
    *,
    cli_exe: str,
    pythonpath: Path,
    work_root: Path,
) -> Dict[str, Any]:
    """Run host startup + full MCP/CLI acceptance for one Maya *version*."""
    record: Dict[str, Any] = {
        "maya_version": version,
        "stage": "not_installed",
        "passed": False,
    }
    mayapy = find_mayapy(version)
    if mayapy is None:
        record["error"] = f"mayapy.exe not found for Maya {version}"
        return record

    record["mayapy"] = str(mayapy)
    ver_root = work_root / f"maya_{version}"
    prefs_dir = ver_root / "prefs"
    reg_dir = ver_root / "reg"
    prefs_dir.mkdir(parents=True, exist_ok=True)
    reg_dir.mkdir(parents=True, exist_ok=True)

    probe_env = dict(os.environ)
    probe_env["MAYA_APP_DIR"] = str(prefs_dir)
    probe = subprocess.run(
        [
            str(mayapy),
            "-c",
            (
                "import sys, maya.standalone; maya.standalone.initialize(name='python'); "
                "from maya import cmds; "
                "print(cmds.about(version=True), cmds.about(apiVersion=True), sys.version.split()[0])"
            ),
        ],
        env=probe_env,
        capture_output=True,
        text=True,
        timeout=90,
    )
    if probe.returncode != 0:
        record["stage"] = "host_startup_failed"
        record["error"] = (probe.stderr or probe.stdout).strip()[-400:]
        return record

    # A wrong-version executable (or a stub) must never satisfy a requested
    # version row. cmds.about(version=True) reports the real Maya release;
    # compare it before any acceptance work is recorded as passed.
    host_probe = probe.stdout.strip().splitlines()[-1].strip()
    probed_version = host_probe.split()[0] if host_probe else ""
    if str(version) not in probed_version:
        record["stage"] = "version_mismatch"
        record["error"] = "requested Maya {} but probe reported {!r}".format(version, host_probe)
        record["host_probe"] = host_probe
        return record

    record["stage"] = "host_startup_only"
    record["host_probe"] = host_probe

    # Core 0.22.2 skips FileRegistry registration entirely when gateway_port
    # is 0. Use a per-version ephemeral gateway port so the runner registers
    # the Maya instance in the isolated registry; no fixed port is shared.
    gateway_port = _free_loopback_port()
    serve_py = ver_root / "serve.py"
    serve_py.write_text(
        (
            "import os, sys, json\n"
            f"sys.path.insert(0, {str(pythonpath)!r})\n"
            "import maya.standalone\n"
            "maya.standalone.initialize(name='python')\n"
            "from dcc_mcp_maya.headless import serve_headless\n"
            "serve_headless(port=0, gateway_port=int(os.environ['MAYAGATE_GATEWAY_PORT']), "
            "registry_dir=os.environ['DCC_MCP_REGISTRY_DIR'])\n"
        ),
        encoding="utf-8",
    )

    srv_env = dict(os.environ)
    srv_env["MAYA_APP_DIR"] = str(prefs_dir)
    srv_env["DCC_MCP_REGISTRY_DIR"] = str(reg_dir)
    srv_env["MAYAGATE_GATEWAY_PORT"] = str(gateway_port)
    srv_env["DCC_MCP_DISABLE_JOB_PERSISTENCE"] = "1"
    srv_env["DCC_MCP_MAYA_JOB_STORAGE"] = ""
    srv_env["DCC_MCP_MAYA_ENABLE_GATEWAY_FAILOVER"] = "0"

    stdout_path = ver_root / "server.out"
    stderr_path = ver_root / "server.err"
    stdout_f = stdout_path.open("w", encoding="utf-8")
    stderr_f = stderr_path.open("w", encoding="utf-8")
    proc = subprocess.Popen(
        [str(mayapy), str(serve_py)],
        env=srv_env,
        stdout=stdout_f,
        stderr=stderr_f,
    )
    try:
        services_file = reg_dir / "services.json"
        maya_entry: Optional[Dict[str, Any]] = None
        deadline = time.monotonic() + 45.0
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                break
            if services_file.is_file():
                try:
                    rows = json.loads(services_file.read_text(encoding="utf-8"))
                    for row in rows:
                        if row.get("dcc_type") == "maya":
                            maya_entry = row
                            break
                except (OSError, json.JSONDecodeError):
                    pass
            if maya_entry is not None:
                break
            time.sleep(0.5)

        if maya_entry is None:
            stdout_f.flush()
            stderr_f.flush()
            err_tail = stderr_path.read_text(encoding="utf-8", errors="replace")[-400:]
            record["error"] = f"Timed out waiting for isolated Maya FileRegistry entry; stderr={err_tail!r}"
            return record

        inst_id = maya_entry["instance_id"]
        short_id = inst_id[:8]
        slug = f"maya.{short_id}.maya_scene__get_scene_info"

        cli_env = dict(srv_env)
        search_res = json.loads(
            _run_cli(
                cli_exe,
                [
                    "--no-auto-gateway",
                    "--output",
                    "json",
                    "search",
                    "--dcc-type",
                    "maya",
                    "--instance-id",
                    inst_id,
                    "--query",
                    "scene",
                ],
                cli_env,
            ).stdout
        )
        _require(search_res.get("total", 0) > 0, f"Empty search result: {search_res}")

        desc_res = json.loads(
            _run_cli(
                cli_exe,
                ["--no-auto-gateway", "--output", "json", "describe", slug],
                cli_env,
            ).stdout
        )
        _require(
            desc_res.get("tool", {}).get("name") == "maya_scene__get_scene_info",
            "describe returned the wrong tool: {!r}".format(desc_res),
        )

        call_res = json.loads(
            _run_cli(
                cli_exe,
                [
                    "--no-auto-gateway",
                    "--output",
                    "json",
                    "call",
                    slug,
                    "--json",
                    "{}",
                ],
                cli_env,
            ).stdout
        )
        _require(call_res.get("success") is True, "call did not succeed: {!r}".format(call_res))
        _require(
            call_res.get("control_route") == "local_mcp_direct",
            "call used an unexpected control route: {!r}".format(call_res),
        )

        neg_reg = ver_root / "reg_neg"
        neg_reg.mkdir(parents=True, exist_ok=True)
        neg_entry = json.loads(json.dumps(maya_entry))
        neg_entry.setdefault("metadata", {})
        neg_entry["metadata"]["dcc_mcp_role"] = "per-dcc-sidecar"
        neg_entry["metadata"]["dispatch_status"] = "ready"
        neg_entry["metadata"].pop("discovery_mcp_url", None)
        (neg_reg / "services.json").write_text(json.dumps([neg_entry]), encoding="utf-8")
        neg_env = dict(cli_env)
        neg_env["DCC_MCP_REGISTRY_DIR"] = str(neg_reg)
        neg_proc = _run_cli(
            cli_exe,
            ["--no-auto-gateway", "--output", "json", "describe", slug],
            neg_env,
            expect_ok=False,
        )
        neg_detail = (neg_proc.stderr + neg_proc.stdout).lower()
        _require(
            neg_proc.returncode != 0,
            "Missing discovery_mcp_url must fail closed: {}".format(neg_detail),
        )
        _require(
            "does not expose a discovery endpoint" in neg_detail
            or "dispatch-only sidecar without discovery_mcp_url" in neg_detail,
            "Failure must be the explicit missing-discovery diagnostic, not an unrelated error: {}".format(neg_detail),
        )

        record["stage"] = "full_acceptance"
        record["passed"] = True
        record["port"] = maya_entry.get("port")
        record["control_route"] = call_res.get("control_route")
        record["search_total"] = search_res.get("total")
        return record
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        stdout_f.close()
        stderr_f.close()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--required-versions", default=",".join(DEFAULT_REQUIRED_VERSIONS))
    parser.add_argument("--cli-exe", default=shutil.which("dccmcp") or "dccmcp")
    parser.add_argument("--pythonpath", type=Path, required=True)
    parser.add_argument("--report-json", type=Path, default=None)
    args = parser.parse_args(argv)

    required = [v.strip() for v in args.required_versions.split(",") if v.strip()]
    if not required:
        raise SystemExit("At least one required Maya version must be specified")

    tmp_base = Path(tempfile.gettempdir())
    if len(str(tmp_base)) > 100 and os.environ.get("LOCALAPPDATA"):
        tmp_base = Path(os.environ["LOCALAPPDATA"]) / "Temp"
        tmp_base.mkdir(parents=True, exist_ok=True)
    work_root = Path(tempfile.mkdtemp(prefix="dmwg_", dir=str(tmp_base)))
    try:
        results = []
        for version in required:
            try:
                results.append(
                    verify_version(
                        version,
                        cli_exe=args.cli_exe,
                        pythonpath=args.pythonpath,
                        work_root=work_root,
                    )
                )
            except Exception as exc:  # noqa: BLE001 - keep the receipt complete
                results.append(
                    {
                        "maya_version": version,
                        "stage": "unexpected_error",
                        "passed": False,
                        "error": f"{type(exc).__name__}: {exc}",
                    }
                )
    finally:
        shutil.rmtree(work_root, ignore_errors=True)

    all_passed = all(r["passed"] and r["stage"] == "full_acceptance" for r in results)
    report = {"required_versions": required, "all_passed": all_passed, "results": results}
    encoded = json.dumps(report, indent=2)
    print(encoded)
    if args.report_json is not None:
        args.report_json.parent.mkdir(parents=True, exist_ok=True)
        args.report_json.write_text(encoded, encoding="utf-8")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
