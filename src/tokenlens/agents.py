"""Usage-source registry.

Phase 1 implements Claude Code only. The other sources are honest stubs:
their on-disk log formats were not grounded in documentation we could
verify during Phase 1, and TokenLens never fakes support. Each stub
reports "not yet supported" so the CLI can say so plainly.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .usage import UsageReport, parse_claude_logs


@dataclass(frozen=True)
class AgentSource:
    name: str
    supported: bool
    note: str


SOURCES: dict[str, AgentSource] = {
    "claude": AgentSource(
        name="claude",
        supported=True,
        note="Claude Code JSONL session logs (~/.claude/projects/**).",
    ),
    "codex": AgentSource(
        name="codex",
        supported=False,
        note="Not yet supported: the Codex session-log format was not "
        "verified against documentation in Phase 1.",
    ),
    "cursor": AgentSource(
        name="cursor",
        supported=False,
        note="Not yet supported: Cursor does not expose a documented local "
        "per-message usage log that Phase 1 could verify.",
    ),
    "gemini": AgentSource(
        name="gemini",
        supported=False,
        note="Not yet supported: the Gemini CLI session-log format was not "
        "verified against documentation in Phase 1.",
    ),
}


def parse_usage(agent: str, base_dir: Path) -> UsageReport:
    """Parse usage for a supported agent. Raises ValueError for stubs."""
    source = SOURCES[agent]
    if not source.supported:
        raise ValueError(source.note)
    if agent == "claude":
        return parse_claude_logs(base_dir)
    raise ValueError(source.note)  # pragma: no cover - registry guard
