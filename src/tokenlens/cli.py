"""TokenLens command-line interface.

  tokenlens context [PATH] [--home]   audit always-loaded context files
  tokenlens usage [--dir PATH] [--agent NAME]
                                      summarise session-log token usage
  tokenlens report [--out FILE] [--path PATH] [--home]
                                      write a self-contained HTML report
  tokenlens mcp                       run the MCP server (stdio) exposing
                                      the audits as tools (needs the
                                      optional 'mcp' package)

Local-only: nothing is uploaded, no API key is used or needed.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agents import SOURCES, parse_usage
from .context_audit import audit_context
from .findings import build_findings
from .report import write_report
from .usage import default_claude_projects_dir


def _fmt(n: int) -> str:
    return f"{n:,}"


def cmd_context(args: argparse.Namespace) -> int:
    root = Path(args.path).expanduser()
    if not root.exists():
        print(f"error: path does not exist: {root}", file=sys.stderr)
        return 2
    audit = audit_context(root, include_home=args.home)
    print(f"TokenLens context audit — {audit.root}")
    print(f"Token counting: {audit.method}")
    print()
    if not audit.files:
        print("No always-loaded context files found.")
    else:
        width = max(len(f.path) for f in audit.files)
        print(f"{'FILE'.ljust(width)}  {'KIND':<12} {'TOKENS':>10}")
        for f in audit.files:
            print(f"{f.path.ljust(width)}  {f.kind:<12} {f.tokens:>10,}")
        print()
        print(f"Context tax: ~{_fmt(audit.total_tokens)} tokens loaded into EVERY session "
              f"({len(audit.files)} files)")
    if audit.mcp_servers:
        print(f"MCP servers configured: {audit.total_mcp_servers}")
        for m in audit.mcp_servers:
            print(f"  {m.config_path}: {m.count} — {', '.join(m.server_names)}")
    findings = build_findings(audit)
    if findings:
        print("\nTop findings:")
        for f in findings[:5]:
            print(f"  [{f.severity}] {f.title}")
    return 0


def cmd_usage(args: argparse.Namespace) -> int:
    source = SOURCES.get(args.agent)
    if source is None:
        print(f"error: unknown agent '{args.agent}' (choose from: {', '.join(SOURCES)})",
              file=sys.stderr)
        return 2
    if not source.supported:
        print(f"{args.agent}: {source.note}")
        return 0
    base = Path(args.dir).expanduser() if args.dir else default_claude_projects_dir()
    report = parse_usage(args.agent, base)
    print(f"TokenLens usage — {source.name} logs at {report.source_dir}")
    if report.totals.records == 0:
        print("No usage records found (no parseable session logs).")
        if report.files_read:
            print(f"({report.files_read} log file(s) read, {report.lines_skipped} line(s) skipped)")
        return 0
    t = report.totals
    print(f"Files read: {report.files_read} · lines skipped: {report.lines_skipped}")
    print(f"Messages with usage: {_fmt(t.records)}")
    print(f"  input:            {_fmt(t.input_tokens):>12}")
    print(f"  output:           {_fmt(t.output_tokens):>12}")
    print(f"  cache creation:   {_fmt(t.cache_creation_input_tokens):>12}")
    print(f"  cache read:       {_fmt(t.cache_read_input_tokens):>12}")
    print(f"  TOTAL:            {_fmt(t.total_tokens):>12}")
    print("\nBy project:")
    for name, tot in sorted(report.by_project.items(), key=lambda kv: -kv[1].total_tokens):
        print(f"  {name:<40} {_fmt(tot.total_tokens):>12} tokens ({tot.records} msgs)")
    print("\nBy model:")
    for name, tot in sorted(report.by_model.items(), key=lambda kv: -kv[1].total_tokens):
        print(f"  {name:<40} {_fmt(tot.total_tokens):>12} tokens ({tot.records} msgs)")
    print("\nBy day:")
    for day in sorted(report.by_day):
        tot = report.by_day[day]
        print(f"  {day:<40} {_fmt(tot.total_tokens):>12} tokens ({tot.records} msgs)")
    return 0


def cmd_report(args: argparse.Namespace) -> int:
    root = Path(args.path).expanduser()
    if not root.exists():
        print(f"error: path does not exist: {root}", file=sys.stderr)
        return 2
    audit = audit_context(root, include_home=args.home)
    usage = None
    base = default_claude_projects_dir()
    if base.exists():
        candidate = parse_usage("claude", base)
        if candidate.totals.records:
            usage = candidate
    out = Path(args.out).expanduser()
    write_report(audit, out, usage)
    print(f"Report written: {out}")
    print(f"Context tax: ~{_fmt(audit.total_tokens)} tokens/session across "
          f"{len(audit.files)} files · {audit.total_mcp_servers} MCP server(s)")
    if usage is not None:
        print(f"Usage included: {_fmt(usage.totals.records)} messages, "
              f"{_fmt(usage.totals.total_tokens)} total tokens from local logs")
    else:
        print("Usage: no local Claude Code logs found — report covers context audit only")
    return 0


def cmd_mcp(args: argparse.Namespace) -> int:
    # Imported lazily: the MCP server needs the optional 'mcp' package,
    # which the plain CLI must not depend on.
    from .mcp_server import run_server

    try:
        run_server()
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tokenlens",
        description="Cross-agent token & context auditor — see where your AI "
        "coding-agent tokens are wasted. Local-only, no API key.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_context = sub.add_parser("context", help="Audit always-loaded context files")
    p_context.add_argument("path", nargs="?", default=".", help="Project directory (default: .)")
    p_context.add_argument("--home", action="store_true",
                           help="Also audit user-level dirs (~/.claude, ~/.cursor, ~/.claude.json server names)")
    p_context.set_defaults(func=cmd_context)

    p_usage = sub.add_parser("usage", help="Summarise token usage from session logs")
    p_usage.add_argument("--dir", default=None, help="Log directory (default: ~/.claude/projects)")
    p_usage.add_argument("--agent", default="claude",
                         help="Log source: claude (supported); codex/cursor/gemini are stubs")
    p_usage.set_defaults(func=cmd_usage)

    p_report = sub.add_parser("report", help="Write a self-contained HTML waste report")
    p_report.add_argument("--out", default="tokenlens-report.html", help="Output HTML file")
    p_report.add_argument("--path", default=".", help="Project directory to audit (default: .)")
    p_report.add_argument("--home", action="store_true", help="Also audit user-level dirs")
    p_report.set_defaults(func=cmd_report)

    p_mcp = sub.add_parser(
        "mcp",
        help="Run the MCP server (stdio) exposing the audits as tools; "
        "requires the optional 'mcp' package (pip install \"tokenlens[mcp]\")",
    )
    p_mcp.set_defaults(func=cmd_mcp)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
