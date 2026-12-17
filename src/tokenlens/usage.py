"""Session-log usage parsing.

Phase 1 supports Claude Code logs: JSONL files under
``~/.claude/projects/**`` (override with --dir).

The exact Claude Code JSONL schema is not a stable public contract, so the
parser is deliberately defensive: for every JSON record it searches
recursively for a nested ``usage`` dict (the shape Claude Code writes at
``message.usage``) and reads whichever of the known token fields exist.
Malformed lines are skipped and counted, never fatal.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

TOKEN_FIELDS = (
    "input_tokens",
    "output_tokens",
    "cache_creation_input_tokens",
    "cache_read_input_tokens",
)


@dataclass
class UsageRecord:
    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0
    model: str = "unknown"
    timestamp: str = ""  # ISO date prefix YYYY-MM-DD when available
    project: str = "unknown"

    @property
    def total_tokens(self) -> int:
        return (
            self.input_tokens
            + self.output_tokens
            + self.cache_creation_input_tokens
            + self.cache_read_input_tokens
        )


@dataclass
class UsageTotals:
    records: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cache_creation_input_tokens: int = 0
    cache_read_input_tokens: int = 0

    def add(self, r: UsageRecord) -> None:
        self.records += 1
        self.input_tokens += r.input_tokens
        self.output_tokens += r.output_tokens
        self.cache_creation_input_tokens += r.cache_creation_input_tokens
        self.cache_read_input_tokens += r.cache_read_input_tokens

    @property
    def total_tokens(self) -> int:
        return (
            self.input_tokens
            + self.output_tokens
            + self.cache_creation_input_tokens
            + self.cache_read_input_tokens
        )


@dataclass
class UsageReport:
    source_dir: str
    files_read: int = 0
    lines_skipped: int = 0
    totals: UsageTotals = field(default_factory=UsageTotals)
    by_project: dict[str, UsageTotals] = field(default_factory=dict)
    by_day: dict[str, UsageTotals] = field(default_factory=dict)
    by_model: dict[str, UsageTotals] = field(default_factory=dict)


def _find_usage(obj: object) -> dict | None:
    """Recursively search a parsed JSON value for a usage dict."""
    if isinstance(obj, dict):
        usage = obj.get("usage")
        if isinstance(usage, dict) and any(k in usage for k in TOKEN_FIELDS):
            return usage
        for value in obj.values():
            found = _find_usage(value)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = _find_usage(item)
            if found is not None:
                return found
    return None


def _find_model(obj: object) -> str | None:
    if isinstance(obj, dict):
        model = obj.get("model")
        if isinstance(model, str) and model:
            return model
        for value in obj.values():
            found = _find_model(value)
            if found:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = _find_model(item)
            if found:
                return found
    return None


def _as_int(value: object) -> int:
    if isinstance(value, bool):
        return 0
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value)
    return 0


def parse_record(obj: object, project: str) -> UsageRecord | None:
    """Extract a UsageRecord from one parsed JSONL record, or None."""
    if not isinstance(obj, dict):
        return None
    usage = _find_usage(obj)
    if usage is None:
        return None
    record = UsageRecord(project=project)
    for f in TOKEN_FIELDS:
        setattr(record, f, _as_int(usage.get(f)))
    model = _find_model(obj)
    if model:
        record.model = model
    ts = obj.get("timestamp")
    if isinstance(ts, str) and len(ts) >= 10:
        record.timestamp = ts[:10]
    return record


def default_claude_projects_dir() -> Path:
    return Path.home() / ".claude" / "projects"


def parse_claude_logs(base_dir: Path) -> UsageReport:
    """Parse all ``*.jsonl`` files under ``base_dir`` (recursively).

    The project name for a record is the name of the directory directly
    under ``base_dir`` that contains its log file (Claude Code names those
    directories after the project path).
    """
    report = UsageReport(source_dir=str(base_dir))
    if not base_dir.exists():
        return report
    for jsonl in sorted(base_dir.rglob("*.jsonl")):
        report.files_read += 1
        try:
            rel = jsonl.relative_to(base_dir)
            project = rel.parts[0] if len(rel.parts) > 1 else base_dir.name
        except ValueError:
            project = "unknown"
        try:
            lines = jsonl.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except (json.JSONDecodeError, ValueError):
                report.lines_skipped += 1
                continue
            record = parse_record(obj, project)
            if record is None:
                continue
            report.totals.add(record)
            report.by_project.setdefault(record.project, UsageTotals()).add(record)
            day = record.timestamp or "unknown-date"
            report.by_day.setdefault(day, UsageTotals()).add(record)
            report.by_model.setdefault(record.model, UsageTotals()).add(record)
    return report
