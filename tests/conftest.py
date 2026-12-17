"""Synthetic fixtures: a fake project tree with context files and fake
Claude Code JSONL logs with known usage numbers."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

# Known content: tests compute expected token counts with the same public
# counter the CLI uses, and assert structural/aggregation facts exactly.
CLAUDE_MD = "# Project rules\nAlways write tests. " * 10
AGENTS_MD_IDENTICAL = CLAUDE_MD  # byte-identical duplicate on purpose
CURSORRULES = "legacy cursor rules\n"
CURSOR_RULE = "---\ndescription: style\n---\nUse tabs.\n"
SKILL_MD = "---\nname: demo-skill\n---\n# Demo skill\nDo the thing carefully.\n"
MCP_JSON = json.dumps(
    {"mcpServers": {"playwright": {"command": "npx"}, "context7": {"command": "npx"}}},
    indent=2,
)


@pytest.fixture()
def project_tree(tmp_path: Path) -> Path:
    root = tmp_path / "proj"
    (root / ".cursor" / "rules").mkdir(parents=True)
    (root / "skills" / "demo-skill").mkdir(parents=True)
    (root / "src").mkdir()
    (root / "CLAUDE.md").write_text(CLAUDE_MD, encoding="utf-8")
    (root / "AGENTS.md").write_text(AGENTS_MD_IDENTICAL, encoding="utf-8")
    (root / ".cursorrules").write_text(CURSORRULES, encoding="utf-8")
    (root / ".cursor" / "rules" / "style.mdc").write_text(CURSOR_RULE, encoding="utf-8")
    (root / "skills" / "demo-skill" / "SKILL.md").write_text(SKILL_MD, encoding="utf-8")
    (root / ".mcp.json").write_text(MCP_JSON, encoding="utf-8")
    (root / "src" / "main.py").write_text("print('not context')\n", encoding="utf-8")
    return root


def _usage_line(input_t: int, output_t: int, cache_c: int, cache_r: int,
                model: str, ts: str) -> str:
    return json.dumps(
        {
            "type": "assistant",
            "timestamp": ts,
            "message": {
                "model": model,
                "usage": {
                    "input_tokens": input_t,
                    "output_tokens": output_t,
                    "cache_creation_input_tokens": cache_c,
                    "cache_read_input_tokens": cache_r,
                },
            },
        }
    )


# Known totals for the fake logs:
#   proj-a: (100 in, 50 out, 10 cc, 1000 cr) + (200, 80, 0, 2000)  -> in 300, out 130, cc 10, cr 3000
#   proj-b: (500, 100, 20, 0)                                       -> in 500, out 100, cc 20, cr 0
#   grand:  in 800, out 230, cc 30, cr 3000, total 4060, records 3
@pytest.fixture()
def logs_dir(tmp_path: Path) -> Path:
    base = tmp_path / "projects"
    a = base / "-home-user-proj-a"
    b = base / "-home-user-proj-b"
    a.mkdir(parents=True)
    b.mkdir(parents=True)
    lines_a = [
        _usage_line(100, 50, 10, 1000, "claude-sonnet-4-5", "2026-11-30T10:00:00Z"),
        _usage_line(200, 80, 0, 2000, "claude-sonnet-4-5", "2026-12-01T09:00:00Z"),
        "{this is not json",  # malformed: must be skipped, not fatal
        json.dumps({"type": "user", "message": {"content": "no usage here"}}),
    ]
    (a / "session1.jsonl").write_text("\n".join(lines_a) + "\n", encoding="utf-8")
    (b / "session2.jsonl").write_text(
        _usage_line(500, 100, 20, 0, "claude-opus-4-5", "2026-12-01T11:00:00Z") + "\n",
        encoding="utf-8",
    )
    return base
