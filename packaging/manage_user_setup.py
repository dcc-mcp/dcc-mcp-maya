#!/usr/bin/env python3
"""Deploy the dcc-mcp-maya userSetup hook without clobbering user code.

The portable ZIP installs a single ``userSetup.py`` into Maya's scripts
directory.  Before this helper existed the installer used a substring check
(``findstr dcc_mcp_maya`` / ``grep dcc_mcp_maya``) and skipped every upgrade
once any adapter text was present.  A 0.9.47 -> 0.9.48 in-place upgrade
therefore left the stale hook behind, missing the batch autoload guard and
producing bootstrap failures in Maya batch sessions.

This helper wraps the packaged hook in a pair of stable markers and replaces
only that marked region.  Everything else in ``userSetup.py`` (operator code,
other tools' hooks) keeps its content.  An unmarked legacy hook from an older
portable ZIP is also recognised and replaced, again keeping the lines the
operator appended after it.

Kept dependency-free and Python 3.7 compatible: it is executed by whatever
interpreter the portable installer can find (Python 3, the ``py`` launcher, or
Maya's bundled ``mayapy``).
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile

BEGIN = "# >>> dcc-mcp-maya portable hook >>>"
END = "# <<< dcc-mcp-maya portable hook <<<"

# Anchor lines of the unmarked hooks shipped in portable ZIPs before markers
# were introduced (0.9.47 and 0.9.48).  The legacy hook spans the module
# docstring through the final module-level terminal call; operator lines were
# appended after it by the old installer.
LEGACY_FIRST = '"""Maya userSetup.py -- auto-load the receipted dcc-mcp-maya module."""'
LEGACY_TERMINAL_RE = re.compile(r"^[ \t]+_retire_if_terminal\(finished=False\)[ \t]*$", re.MULTILINE)


def _read(path):
    """Read a UTF-8 text file, tolerating a BOM, with strict decoding."""
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return raw.decode("utf-8")


def _newline_for(text):
    return "\r\n" if "\r\n" in text else "\n"


def _as_lines(text):
    """Split into logical lines without keeping line terminators."""
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def _strip_existing_markers(hook_text):
    """Drop marker lines already present in a packaged hook (defensive)."""
    kept = [line for line in _as_lines(hook_text) if line.strip() not in (BEGIN, END)]
    return "\n".join(kept)


def managed_block(packaged_hook):
    """Return the packaged hook wrapped in stable managed markers."""
    hook = _strip_existing_markers(packaged_hook).strip("\n")
    lines = [BEGIN] + (hook.split("\n") if hook else []) + [END]
    return "\n".join(lines)


def _replace_marked(lines, block):
    """Replace an existing marked block in-place. Return True on success."""
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == BEGIN)
        end = next(i for i, line in enumerate(lines[start + 1 :], start + 1) if line.strip() == END)
    except StopIteration:
        return False
    lines[start : end + 1] = block.split("\n")
    return True


def _replace_legacy(lines, block):
    """Replace an unmarked legacy hook, preserving lines appended by the user."""
    start = next((i for i, line in enumerate(lines) if line.strip() == LEGACY_FIRST), None)
    if start is None:
        return False
    terminal = None
    joined = "\n".join(lines)
    for match in LEGACY_TERMINAL_RE.finditer(joined):
        line_index = joined.count("\n", 0, match.start())
        if line_index >= start:
            terminal = line_index
    if terminal is None:
        # A truncated or hand-edited legacy hook has no recognisable end; do
        # not guess where operator code begins.
        return False
    lines[start : terminal + 1] = block.split("\n")
    return True


def render_user_setup(current, packaged_hook):
    """Return installed hook content with only the managed block refreshed.

    Operator lines outside the managed (or legacy) region keep their content;
    CRLF files stay CRLF.  The result always ends with a newline.
    """
    newline = _newline_for(current or packaged_hook)
    lines = _as_lines(current) if current else []
    block = managed_block(packaged_hook)

    if not _replace_marked(lines, block) and not _replace_legacy(lines, block):
        # No recognised adapter content: append after the operator's code
        # rather than overwriting anything.
        while lines and not lines[-1].strip():
            lines.pop()
        if lines:
            lines.append("")
        lines.extend(block.split("\n"))

    text = "\n".join(lines).rstrip("\r\n") + "\n"
    # Emit in the file's dominant style so a second run compares byte-equal.
    return text.replace("\n", newline) if newline == "\r\n" else text


def _atomic_write(path, content):
    """Write text next to the target then replace it in one step."""
    directory = os.path.dirname(os.path.abspath(path)) or "."
    data = content.encode("utf-8")
    handle = tempfile.NamedTemporaryFile(mode="wb", dir=directory, prefix=".userSetup-", suffix=".tmp", delete=False)
    try:
        with handle:
            handle.write(data)
        os.replace(handle.name, path)
    except Exception:
        try:
            os.unlink(handle.name)
        except OSError:
            pass
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description="Deploy the dcc-mcp-maya userSetup hook safely")
    parser.add_argument("--packaged", required=True, help="Path to the hook shipped in the portable ZIP")
    parser.add_argument("--dest", required=True, help="Path to the installed userSetup.py")
    parser.add_argument("--check-only", action="store_true", help="Exit 1 if the installed hook is stale")
    args = parser.parse_args(argv)

    try:
        packaged_hook = _read(args.packaged)
    except (OSError, UnicodeDecodeError) as exc:
        print("ERROR: cannot read packaged hook: %s" % exc, file=sys.stderr)
        return 2

    current = ""
    if os.path.isfile(args.dest):
        try:
            current = _read(args.dest)
        except (OSError, UnicodeDecodeError) as exc:
            print("ERROR: cannot read installed userSetup.py: %s" % exc, file=sys.stderr)
            return 2

    rendered = render_user_setup(current, packaged_hook)
    if rendered == current:
        print("  userSetup.py hook already current; nothing to do.")
        return 0
    if args.check_only:
        print("  userSetup.py hook is stale.", file=sys.stderr)
        return 1
    try:
        _atomic_write(args.dest, rendered)
    except OSError as exc:
        print("ERROR: cannot write installed userSetup.py: %s" % exc, file=sys.stderr)
        return 2
    print("  Refreshed managed userSetup hook (user lines preserved).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
