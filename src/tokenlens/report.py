"""Self-contained HTML waste report: one file, inline CSS, no external
assets, nothing uploaded anywhere. The report is the shareable artefact —
open it in any browser or attach it anywhere."""

from __future__ import annotations

import html
from datetime import datetime, timezone
from pathlib import Path

from .context_audit import ContextAudit
from .findings import Finding, build_findings
from .usage import UsageReport

_CSS = """
body{font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;margin:0;background:#0f1115;color:#e8eaf0}
main{max-width:880px;margin:0 auto;padding:32px 20px 64px}
h1{font-size:28px;margin:0 0 4px} h2{font-size:19px;margin:32px 0 10px;color:#9fd0ff}
.sub{color:#9aa3b2;margin:0 0 24px}
.cards{display:flex;gap:12px;flex-wrap:wrap}
.card{background:#171b23;border:1px solid #262c38;border-radius:10px;padding:14px 18px;min-width:150px}
.card .n{font-size:24px;font-weight:700}.card .l{color:#9aa3b2;font-size:12px;text-transform:uppercase;letter-spacing:.06em}
table{width:100%;border-collapse:collapse;background:#171b23;border:1px solid #262c38;border-radius:10px;overflow:hidden}
th,td{padding:8px 12px;text-align:left;font-size:14px;border-bottom:1px solid #232833}
th{color:#9aa3b2;font-size:12px;text-transform:uppercase;letter-spacing:.05em}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
.finding{background:#171b23;border:1px solid #262c38;border-left:4px solid #5b6b82;border-radius:8px;padding:12px 16px;margin:10px 0}
.finding.high{border-left-color:#ff6b6b}.finding.medium{border-left-color:#ffb84d}
.finding .t{font-weight:600}.finding p{margin:6px 0 0;color:#c6ccd8}
footer{margin-top:40px;color:#69707d;font-size:13px}
code{background:#232833;padding:1px 5px;border-radius:4px}
"""


def _esc(value: object) -> str:
    return html.escape(str(value))


def render_report(
    audit: ContextAudit,
    usage: UsageReport | None = None,
    findings: list[Finding] | None = None,
) -> str:
    if findings is None:
        findings = build_findings(audit, usage)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    file_rows = "\n".join(
        f"<tr><td>{_esc(f.path)}</td><td>{_esc(f.kind)}</td>"
        f"<td class='num'>{f.tokens:,}</td><td class='num'>{f.chars:,}</td></tr>"
        for f in audit.files
    ) or "<tr><td colspan='4'>No always-loaded context files found.</td></tr>"

    usage_html = ""
    if usage is not None and usage.totals.records:
        t = usage.totals
        project_rows = "\n".join(
            f"<tr><td>{_esc(name)}</td><td class='num'>{tot.records:,}</td>"
            f"<td class='num'>{tot.total_tokens:,}</td></tr>"
            for name, tot in sorted(usage.by_project.items(), key=lambda kv: -kv[1].total_tokens)
        )
        usage_html = f"""
<h2>Session-log usage (Claude Code)</h2>
<div class="cards">
  <div class="card"><div class="n">{t.records:,}</div><div class="l">messages w/ usage</div></div>
  <div class="card"><div class="n">{t.total_tokens:,}</div><div class="l">total tokens (all types)</div></div>
  <div class="card"><div class="n">{t.input_tokens:,}</div><div class="l">input tokens</div></div>
  <div class="card"><div class="n">{t.output_tokens:,}</div><div class="l">output tokens</div></div>
  <div class="card"><div class="n">{t.cache_read_input_tokens:,}</div><div class="l">cache-read tokens</div></div>
</div>
<table><tr><th>Project</th><th class="num">Messages</th><th class="num">Total tokens</th></tr>
{project_rows}</table>"""

    findings_html = "\n".join(
        f"<div class='finding {_esc(f.severity)}'><span class='t'>{_esc(f.title)}</span>"
        f"<p>{_esc(f.detail)}</p></div>"
        for f in findings
    ) or "<p>No findings — nothing above the audit thresholds.</p>"

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TokenLens report — {_esc(audit.root)}</title><style>{_CSS}</style></head>
<body><main>
<h1>TokenLens — token &amp; context waste report</h1>
<p class="sub">Root: <code>{_esc(audit.root)}</code> · generated {now} · generated locally, nothing uploaded</p>
<div class="cards">
  <div class="card"><div class="n">{audit.total_tokens:,}</div><div class="l">context tax / session (tokens)</div></div>
  <div class="card"><div class="n">{len(audit.files)}</div><div class="l">context files</div></div>
  <div class="card"><div class="n">{audit.total_mcp_servers}</div><div class="l">MCP servers configured</div></div>
</div>
<h2>Always-loaded context files</h2>
<table><tr><th>File</th><th>Kind</th><th class="num">Tokens</th><th class="num">Chars</th></tr>
{file_rows}</table>
<p class="sub">Token counts: {_esc(audit.method)}. tiktoken counts use the cl100k_base encoding as a
reproducible proxy — not any vendor's exact tokenizer. Estimates are labelled as estimates.</p>
{usage_html}
<h2>Findings &amp; savings suggestions</h2>
{findings_html}
<footer>TokenLens · Local-only audit — your files and logs never leave this machine.
Savings figures are measured file sizes ("up to ~X tokens per session"), never invented percentages.</footer>
</main></body></html>
"""


def write_report(
    audit: ContextAudit,
    out_path: Path,
    usage: UsageReport | None = None,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_report(audit, usage), encoding="utf-8")
    return out_path
