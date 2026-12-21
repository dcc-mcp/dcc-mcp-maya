"""Gate: every shipped SKILL.md explicitly declares RecallContext metadata.

The four ``metadata.dcc-mcp.recall-context`` fields are consumed by
``dcc-mcp-core``'s recall/skill-selection machinery. Coverage is defined as the
number of skills carrying an explicit, non-empty declaration — values are never
derived at runtime from ``metadata.dcc-mcp.dcc`` or ``stage``.

Keep this test Python 3.7 compatible (organization red line).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

import pytest

try:
    import yaml
except ImportError:  # pragma: no cover - pyyaml is a dev dependency
    yaml = None

REPO_ROOT = Path(__file__).resolve().parents[1]
SHIPPED_SKILL_ROOTS = (
    "src/dcc_mcp_maya/skills",
    "skills",
    "examples/skills",
    "examples/standalone/custom-skills",
)
RECALL_CONTEXT_FIELDS = ("app_type", "domain", "workflow_stage", "task_category")


def _shipped_skill_files() -> List[Path]:
    """Return every ``SKILL.md`` on disk under shipped skill roots.

    Disk scanning avoids a ``git`` subprocess so the gate works in containers
    with dubious repository ownership and in source distributions without git.
    """
    paths: List[Path] = []
    for root in SHIPPED_SKILL_ROOTS:
        base = REPO_ROOT / root
        if base.is_dir():
            paths.extend(base.glob("*/SKILL.md"))
    return sorted(paths)


def _frontmatter(path: Path) -> Dict[str, object]:
    """Parse the leading YAML frontmatter block of a SKILL.md file."""
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()
    assert lines and lines[0] == "---", "{} must start with YAML frontmatter".format(path)
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise AssertionError("{} has unterminated YAML frontmatter".format(path))
    block = "\n".join(lines[1:end])
    assert yaml is not None, "PyYAML is required for this gate"
    data = yaml.safe_load(block)
    assert isinstance(data, dict), "{} frontmatter must be a mapping".format(path)
    return data


def _recall_context(path: Path) -> Optional[Dict[str, object]]:
    """Return the explicit ``metadata.dcc-mcp.recall-context`` mapping, if any."""
    fm = _frontmatter(path)
    metadata = fm.get("metadata") or {}
    if not isinstance(metadata, dict):
        return None
    dcc_mcp = metadata.get("dcc-mcp") or {}
    if not isinstance(dcc_mcp, dict):
        return None
    recall = dcc_mcp.get("recall-context")
    return recall if isinstance(recall, dict) else None


def _non_empty_str(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def test_shipped_skills_explicitly_declare_recall_context():
    """100% of shipped skills declare all four non-empty RecallContext fields."""
    skills = _shipped_skill_files()
    assert len(skills) >= 38, "unexpected shipped skill count: {}".format(len(skills))

    missing: List[str] = []
    incomplete: List[str] = []
    for path in skills:
        recall = _recall_context(path)
        if recall is None:
            missing.append(path.relative_to(REPO_ROOT).as_posix())
            continue
        bad = [field for field in RECALL_CONTEXT_FIELDS if not _non_empty_str(recall.get(field))]
        if bad:
            incomplete.append("{}: {}".format(path.relative_to(REPO_ROOT).as_posix(), ", ".join(bad)))

    assert not missing, "skills missing recall-context ({}): {}".format(len(missing), missing)
    assert not incomplete, "skills with incomplete recall-context: {}".format(incomplete)


@pytest.mark.parametrize("field", RECALL_CONTEXT_FIELDS)
def test_recall_context_fields_are_declared_for_every_shipped_skill(field):
    """Each RecallContext field is individually non-empty across all shipped skills."""
    for path in _shipped_skill_files():
        recall = _recall_context(path)
        assert recall is not None, "{} missing recall-context".format(path)
        assert _non_empty_str(recall.get(field)), "{} missing recall-context.{}".format(path, field)
