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
other tools' hooks) keeps its bytes exactly.  An unmarked legacy hook from an
older portable ZIP is also recognised and replaced, again keeping the lines
the operator appended after it.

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
# were introduced (0.9.47 and 0.48).  The legacy hook spans the module
# docstring through the final module-level terminal call; operator lines were
# appended after it by the old installer.
LEGACY_FIRST = '"""Maya userSetup.py -- auto-load the receipted dcc-mcp-maya module."""'
LEGACY_TERMINAL_RE = re.compile(r"^[ \t]+_retire_if_terminal\(finished=False\)[ \t]*$", re.MULTILINE)
# ``from __future__`` has to stay at the top of a module.  When the hook is
# appended after operator code it must be dropped; the hook uses no Python
# 3.7-incompatible annotation syntax, so this is safe.
FUTURE_IMPORT_RE = re.compile(r"^[ \t]*from[ \t]+__future__[ \t]+import[ \t]+[^\n#]*\n?", re.MULTILINE)


class MarkerError(ValueError):
    """Raised when marker lines are incomplete or nested."""


def _read(path):
    """Read a UTF-8 text file, tolerating a BOM, with strict decoding."""
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    return raw.decode("utf-8")


def _splitlines_keepends(text):
    """Split into lines, keeping each line's original terminator."""
    return text.splitlines(keepends=True)


def _line_content(line):
    """Return a line's text without its terminator."""
    return line.rstrip("\r\n")


def _marker_positions(lines):
    """Return (begin_indices, end_indices) for marker lines."""
    begins = [i for i, line in enumerate(lines) if _line_content(line).strip() == BEGIN]
    ends = [i for i, line in enumerate(lines) if _line_content(line).strip() == END]
    return begins, ends


def _validate_markers(lines):
    """Reject incomplete or nested marker pairs before any write.

    A single BEGIN with a later END, or an END before its BEGIN, makes a
    future update pair unrelated markers and delete operator code in between.
    Refuse to touch such a file instead of compounding the damage.
    """
    begins, ends = _marker_positions(lines)
    if not begins and not ends:
        return
    if len(begins) != 1 or len(ends) != 1 or begins[0] >= ends[0]:
        raise MarkerError("userSetup.py has incomplete or nested managed-hook markers")


def _strip_existing_markers(hook_text):
    """Drop marker lines already present in a packaged hook (defensive)."""
    kept = [line for line in _splitlines_keepends(hook_text) if _line_content(line).strip() not in (BEGIN, END)]
    return "".join(kept)


def managed_block(packaged_hook, *, append_after_code=False):
    """Return the packaged hook wrapped in stable managed markers.

    ``append_after_code`` drops ``from __future__`` imports: they are only
    legal at the start of a module, and this block is being inserted after
    operator statements.
    """
    hook = _strip_existing_markers(packaged_hook)
    if append_after_code:
        hook = FUTURE_IMPORT_RE.sub("", hook)
    hook = hook.strip("\n")
    body = _splitlines_keepends(hook) if hook else []
    if body and not _line_content(body[-1]).endswith("\n"):  # pragma: no cover - defensive
        body[-1] = _line_content(body[-1]) + "\n"
    return [BEGIN + "\n"] + body + [END + "\n"]


def _prefix_suffix(lines, start, end):
    """Preserve the exact bytes before and after the replaced region."""
    return lines[:start], lines[end:]


def _adopt_newlines(block, text):
    """Match the managed block's line endings to the installed file's style.

    The prefix and suffix are kept byte-for-byte; only the newly generated
    block follows the file's dominant convention so the result is consistent.
    """
    if "\r\n" in text and "\n" not in text.replace("\r\n", ""):
        return [line.replace("\n", "\r\n") for line in block]
    return block


def render_user_setup(current, packaged_hook):
    """Return installed hook content with only the managed block refreshed.

    Bytes outside the managed (or legacy) region are preserved exactly,
    including each line's terminator and trailing blank lines.  A file with
    no recognised adapter content gets the block appended; in that case the
    shipped ``from __future__`` import is dropped so the result compiles.
    """
    lines = _splitlines_keepends(current) if current else []
    _validate_markers(lines)  # fail closed on incomplete/nested markers

    begins, ends = _marker_positions(lines)
    if begins and ends:
        block = _adopt_newlines(managed_block(packaged_hook), current)
        prefix, suffix = _prefix_suffix(lines, begins[0], ends[0] + 1)
        return "".join(prefix + block + suffix)

    # Legacy hook: replace only its region, keeping the operator's prefix and
    # suffix byte for byte (the shipped future import is legal at the start).
    legacy_start = next(
        (i for i, line in enumerate(lines) if _line_content(line).strip() == LEGACY_FIRST),
        None,
    )
    if legacy_start is not None:
        joined = "\n".join(_line_content(line) for line in lines)
        terminal = None
        for match in LEGACY_TERMINAL_RE.finditer(joined):
            line_index = joined.count("\n", 0, match.start())
            if line_index >= legacy_start:
                terminal = line_index
        if terminal is not None:
            block = _adopt_newlines(managed_block(packaged_hook), current)
            prefix, suffix = _prefix_suffix(lines, legacy_start, terminal + 1)
            return "".join(prefix + block + suffix)

    # No recognised adapter content: append the block after operator code.
    block = _adopt_newlines(managed_block(packaged_hook, append_after_code=True), current)
    if lines and not any(_line_content(line).strip() for line in lines):
        # A blank-only file: replace it rather than burying the hook in blanks.
        return "".join(block)
    return "".join(lines + block)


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

    try:
        rendered = render_user_setup(current, packaged_hook)
    except MarkerError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        return 2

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
