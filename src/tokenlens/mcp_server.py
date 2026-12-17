"""TokenLens MCP server mode (stdio).

Exposes the local audits as MCP tools so any MCP client (Claude Code,
Cursor, VS Code, ...) can ask "where are my tokens going?" directly:

  audit_context(path, include_home)
      JSON summary of the always-loaded context audit for a project.
  audit_usage(dir)
      JSON summary of Claude Code session-log usage in a log directory.
  generate_report(path, out, include_home)
      Writes the self-contained HTML waste report; returns a JSON summary.

Run it with ``tokenlens mcp`` or the ``tokenlens-mcp`` console script.

Everything is computed locally from the caller's own files — the exact
same code paths as the CLI. No network calls, no API key. The audit
functions are plain Python (returning dicts) so they can be unit-tested
without the MCP SDK; the SDK is only needed to serve them.

Requires the optional ``mcp`` package:  pip install "tokenlens[mcp]"
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .agents import parse_usage
from .context_audit import ContextAudit, audit_context
from .findings import build_findings
from .report import write_report
from .usage import UsageReport, UsageTotals, default_claude_projects_dir

SERVER_NAME = "tokenlens"
SERVER_INSTRUCTIONS = (
    "TokenLens audits where an AI coding agent's tokens are wasted: the "
    "always-loaded context files (CLAUDE.md, AGENTS.md, Cursor rules, "
    "SKILL.md files, MCP configs) charged to every session, and the token "
    "usage recorded in local Claude Code session logs. All analysis is "
    "local; no files or logs leave the machine."
)


# --------------------------------------------------------------------------
# Tool logic (SDK-independent, unit-testable)
# --------------------------------------------------------------------------

def _totals_dict(t: UsageTotals) -> dict:
    return {
        "records": t.records,
        "input_tokens": t.input_tokens,
        "output_tokens": t.output_tokens,
        "cache_creation_input_tokens": t.cache_creation_input_tokens,
        "cache_read_input_tokens": t.cache_read_input_tokens,
        "total_tokens": t.total_tokens,
    }


def _audit_dict(audit: ContextAudit) -> dict:
    return {
        "root": audit.root,
        "counting_method": audit.method,
        "total_context_tokens_per_session": audit.total_tokens,
        "file_count": len(audit.files),
        "files": [
            {"path": f.path, "kind": f.kind, "tokens": f.tokens, "chars": f.chars}
            for f in audit.files
        ],
        "mcp_servers": [
            {"config": m.config_path, "count": m.count, "servers": m.server_names}
            for m in audit.mcp_servers
        ],
        "total_mcp_servers": audit.total_mcp_servers,
        "findings": [
            {
                "severity": f.severity,
                "title": f.title,
                "detail": f.detail,
                "saving_tokens_per_session": f.saving_tokens_per_session,
            }
            for f in build_findings(audit)
        ],
    }


def audit_context_result(path: str = ".", include_home: bool = False) -> dict:
    """Run the context audit for ``path`` and return a JSON-ready dict."""
    root = Path(path).expanduser()
    if not root.exists():
        raise ValueError(f"path does not exist: {root}")
    return _audit_dict(audit_context(root, include_home=include_home))


def audit_usage_result(dir: str | None = None) -> dict:
    """Summarise Claude Code session-log usage and return a JSON-ready dict.

    ``dir`` defaults to ~/.claude/projects, the same default as the CLI.
    (The parameter is named ``dir`` to match the MCP tool schema.)
    """
    base = Path(dir).expanduser() if dir else default_claude_projects_dir()
    report: UsageReport = parse_usage("claude", base)
    return {
        "source_dir": report.source_dir,
        "files_read": report.files_read,
        "lines_skipped": report.lines_skipped,
        "totals": _totals_dict(report.totals),
        "by_project": {k: _totals_dict(v) for k, v in report.by_project.items()},
        "by_day": {k: _totals_dict(v) for k, v in report.by_day.items()},
        "by_model": {k: _totals_dict(v) for k, v in report.by_model.items()},
    }


def generate_report_result(
    path: str = ".",
    out: str = "tokenlens-report.html",
    include_home: bool = False,
) -> dict:
    """Write the HTML waste report for ``path`` and return a JSON summary.

    Mirrors the CLI ``report`` command: local Claude Code usage is included
    when parseable logs exist on this machine.
    """
    root = Path(path).expanduser()
    if not root.exists():
        raise ValueError(f"path does not exist: {root}")
    audit = audit_context(root, include_home=include_home)
    usage: UsageReport | None = None
    base = default_claude_projects_dir()
    if base.exists():
        candidate = parse_usage("claude", base)
        if candidate.totals.records:
            usage = candidate
    out_path = write_report(audit, Path(out).expanduser(), usage)
    return {
        "report_path": str(out_path),
        "root": audit.root,
        "counting_method": audit.method,
        "context_tax_tokens_per_session": audit.total_tokens,
        "file_count": len(audit.files),
        "total_mcp_servers": audit.total_mcp_servers,
        "usage_included": usage is not None,
        "usage_records": usage.totals.records if usage is not None else 0,
        "usage_total_tokens": usage.totals.total_tokens if usage is not None else 0,
    }


# --------------------------------------------------------------------------
# MCP server wiring (requires the optional `mcp` package)
# --------------------------------------------------------------------------

def _load_server_class():
    """Return the SDK's high-level server class, or None if not installed.

    mcp >= 2 renamed FastMCP to MCPServer (mcp.server.mcpserver);
    mcp 1.x exposes FastMCP (mcp.server.fastmcp). Both share the
    decorator API used below.
    """
    try:
        from mcp.server.mcpserver import MCPServer

        return MCPServer
    except ImportError:
        pass
    try:
        from mcp.server.fastmcp import FastMCP

        return FastMCP
    except ImportError:
        return None


def build_server():
    """Build the MCP server with the three TokenLens tools registered."""
    server_class = _load_server_class()
    if server_class is None:
        raise RuntimeError(
            "the TokenLens MCP server needs the 'mcp' package — "
            'install it with: pip install "tokenlens[mcp]"'
        )
    server = server_class(SERVER_NAME, instructions=SERVER_INSTRUCTIONS)

    @server.tool()
    def audit_context(path: str = ".", include_home: bool = False) -> str:
        """Audit the always-loaded context files of a project.

        Measures the per-session "context tax": CLAUDE.md / AGENTS.md
        files (including byte-identical duplicates), Cursor rules,
        SKILL.md files and MCP configs under `path`, with rule-based
        findings. With include_home, also audits user-level locations
        (~/.claude, ~/.cursor, and MCP server *names* only from
        ~/.claude.json). Returns a JSON summary.
        """
        return json.dumps(audit_context_result(path, include_home), indent=2)

    @server.tool()
    def audit_usage(dir: str | None = None) -> str:
        """Summarise token usage from local Claude Code session logs.

        Aggregates input/output/cache tokens per project, per day and per
        model from the JSONL logs in `dir` (default: ~/.claude/projects).
        Returns a JSON summary.
        """
        return json.dumps(audit_usage_result(dir), indent=2)

    @server.tool()
    def generate_report(
        path: str = ".",
        out: str = "tokenlens-report.html",
        include_home: bool = False,
    ) -> str:
        """Write the shareable TokenLens HTML waste report for a project.

        Runs the context audit for `path` (plus local Claude Code usage
        when logs exist) and writes a single self-contained HTML file to
        `out`. Returns a JSON summary including the report path.
        """
        return json.dumps(generate_report_result(path, out, include_home), indent=2)

    return server


def run_server() -> None:
    """Serve the TokenLens tools over stdio until the client disconnects."""
    build_server().run(transport="stdio")


def main() -> int:
    """Console entry point for the ``tokenlens-mcp`` script."""
    try:
        run_server()
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
