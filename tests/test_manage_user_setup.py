"""Tests for the portable installer's managed userSetup.py hook updater.

Regression guard for the 0.9.47 -> 0.9.48 in-place upgrade failure: the old
installer skipped the hook whenever any ``dcc_mcp_maya`` text was present,
leaving a stale hook (no batch autoload guard) installed.  These tests pin the
contract that the managed block is refreshed while operator lines survive.
"""

from __future__ import annotations

import importlib.util as _ilu
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANAGER = PROJECT_ROOT / "packaging" / "manage_user_setup.py"

_spec = _ilu.spec_from_file_location("manage_user_setup", str(MANAGER))
manager = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(manager)


def _packaged_hook(tmp_path: Path, body: str = 'HOOK = "v1"\n') -> Path:
    path = tmp_path / "packaged_userSetup.py"
    path.write_text(body, encoding="utf-8")
    return path


def _run(tmp_path: Path, packaged: Path, dest: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(MANAGER), "--packaged", str(packaged), "--dest", str(dest), *extra],
        capture_output=True,
        text=True,
    )


class TestRenderUserSetup:
    def test_fresh_install_wraps_hook_in_markers(self):
        result = manager.render_user_setup("", 'HOOK = "v1"\n')

        assert result.startswith(manager.BEGIN + "\n")
        assert (manager.END + "\n") in result
        assert 'HOOK = "v1"' in result

    def test_marked_upgrade_replaces_only_managed_block(self):
        installed = (
            "# operator header\n"
            + manager.BEGIN
            + "\n"
            + 'HOOK = "v1"\n'
            + manager.END
            + "\n"
            + "USER_KEEP_MARKER = True\n"
        )

        result = manager.render_user_setup(installed, 'HOOK = "v2"\n')

        assert 'HOOK = "v2"' in result
        assert 'HOOK = "v1"' not in result
        assert "# operator header" in result
        assert "USER_KEEP_MARKER = True" in result
        assert result.count(manager.BEGIN) == 1
        assert result.count(manager.END) == 1

    def test_legacy_unmarked_hook_is_replaced_and_user_lines_kept(self):
        legacy = (
            '"""Maya userSetup.py -- auto-load the receipted dcc-mcp-maya module."""\n'
            "import logging\n"
            "    _retire_if_terminal(finished=False)\n"
            "\n"
            "# USER_CUSTOM_LINE_PIP5936_DO_NOT_REMOVE\n"
            'USER_KEEP_MARKER = "kept"\n'
        )

        result = manager.render_user_setup(legacy, 'HOOK = "v2"\n')

        assert 'HOOK = "v2"' in result
        assert manager.BEGIN in result
        assert "import logging" not in result
        assert "# USER_CUSTOM_LINE_PIP5936_DO_NOT_REMOVE" in result
        assert 'USER_KEEP_MARKER = "kept"' in result

    def test_crlf_file_stays_crlf(self):
        installed = "# operator\r\n" + manager.BEGIN + "\r\n" + 'HOOK = "v1"\r\n' + manager.END + "\r\n"

        result = manager.render_user_setup(installed, 'HOOK = "v2"\n')

        assert "\r\n" in result
        assert "\n" not in result.replace("\r\n", "")

    def test_render_is_idempotent(self):
        first = manager.render_user_setup("", 'HOOK = "v1"\n')
        second = manager.render_user_setup(first, 'HOOK = "v1"\n')

        assert second == first

    def test_unrecognised_file_appends_without_overwriting(self):
        result = manager.render_user_setup("# purely user content\n", 'HOOK = "v1"\n')

        assert "# purely user content" in result
        assert 'HOOK = "v1"' in result


class TestCli:
    def test_cli_upgrade_and_rerun_is_noop(self, tmp_path):
        packaged = _packaged_hook(tmp_path, 'HOOK = "v2"\n')
        dest = tmp_path / "userSetup.py"
        dest.write_text(
            manager.BEGIN + "\n" + 'HOOK = "v1"\n' + manager.END + "\n# keep me\n",
            encoding="utf-8",
        )

        first = _run(tmp_path, packaged, dest)
        assert first.returncode == 0, first.stderr
        content = dest.read_text(encoding="utf-8")
        assert 'HOOK = "v2"' in content and "# keep me" in content

        second = _run(tmp_path, packaged, dest)
        assert second.returncode == 0, second.stderr
        assert "already current" in second.stdout
        assert dest.read_text(encoding="utf-8") == content

    def test_check_only_flags_stale_hook_without_writing(self, tmp_path):
        packaged = _packaged_hook(tmp_path, 'HOOK = "v2"\n')
        dest = tmp_path / "userSetup.py"
        original = manager.BEGIN + "\n" + 'HOOK = "v1"\n' + manager.END + "\n"
        dest.write_text(original, encoding="utf-8")

        result = _run(tmp_path, packaged, dest, "--check-only")

        assert result.returncode == 1
        assert dest.read_text(encoding="utf-8") == original


@pytest.mark.parametrize("hook", ["maya/userSetup.py"], ids=["shipped"])
def test_shipped_hook_wraps_cleanly(hook):
    shipped = (PROJECT_ROOT / hook).read_text(encoding="utf-8")
    rendered = manager.render_user_setup("", shipped)

    assert rendered.count(manager.BEGIN) == 1
    assert rendered.count(manager.END) == 1
    assert '"""Maya userSetup.py' in rendered
    assert "_retire_if_terminal(finished=False)" in rendered


class TestReviewRegressions:
    """Guards for exact-head review findings on the managed hook updater."""

    def test_append_after_operator_code_compiles(self):
        """A future import must never land after operator statements."""
        shipped = (PROJECT_ROOT / "maya" / "userSetup.py").read_text(encoding="utf-8")
        rendered = manager.render_user_setup(
            "import os\n# dcc_mcp_maya manual integration\nUSER_SETTING = True\n", shipped
        )
        compile(rendered, "userSetup.py", "exec")  # raises SyntaxError on regression
        assert "from __future__ import annotations" not in rendered

    @pytest.mark.parametrize(
        "broken",
        [
            "# >>> dcc-mcp-maya portable hook >>>\n# operator code, no END\n",
            "# <<< dcc-mcp-maya portable hook <<<\n# orphan END\n",
            "# >>> dcc-mcp-maya portable hook >>>\n# >>> dcc-mcp-maya portable hook >>>\n",
        ],
    )
    def test_incomplete_or_nested_markers_are_rejected(self, broken):
        with pytest.raises(manager.MarkerError):
            manager.render_user_setup(broken, 'HOOK = "v2"\n')

    def test_suffix_bytes_preserved_exactly(self):
        """Trailing blank lines after the managed block must survive a refresh."""
        suffix = "# operator suffix\n\n\n"
        installed = manager.render_user_setup("", 'HOOK = "v1"\n') + suffix
        result = manager.render_user_setup(installed, 'HOOK = "v2"\n')
        assert result.endswith(suffix)
        assert result.count(manager.BEGIN) == 1

    def test_crlf_file_keeps_crlf_in_managed_block(self):
        installed = "# operator\r\n" + manager.BEGIN + "\r\n" + 'HOOK = "v1"\r\n' + manager.END + "\r\n"
        result = manager.render_user_setup(installed, 'HOOK = "v2"\n')
        assert "\n" not in result.replace("\r\n", "")
        assert result.startswith("# operator\r\n")


def test_install_shell_probes_maya_2023_mayapy():
    """Maya 2023 is a supported macOS host and must get a mayapy probe."""
    installer = (PROJECT_ROOT / "packaging" / "install.sh").read_text(encoding="utf-8")
    assert "/Applications/Autodesk/maya2023/Maya.app/Contents/bin/mayapy" in installer
