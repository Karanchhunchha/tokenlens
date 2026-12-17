from pathlib import Path

from tokenlens.cli import main
from tokenlens.context_audit import audit_context
from tokenlens.findings import build_findings
from tokenlens.report import render_report, write_report
from tokenlens.usage import parse_claude_logs


def test_findings_include_duplicate_and_mcp(project_tree):
    audit = audit_context(project_tree)
    findings = build_findings(audit)
    titles = " | ".join(f.title for f in findings)
    assert "Duplicated instruction files" in titles
    assert "MCP server(s) configured" in titles
    # Savings claims must be measured sizes only.
    dup = next(f for f in findings if "Duplicated" in f.title)
    claude_tokens = next(f.tokens for f in audit.files if f.kind == "claude-md")
    assert dup.saving_tokens_per_session == claude_tokens


def test_html_report_is_self_contained(project_tree, logs_dir, tmp_path):
    audit = audit_context(project_tree)
    usage = parse_claude_logs(logs_dir)
    out = write_report(audit, tmp_path / "r.html", usage)
    html = out.read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in html
    assert "context tax" in html.lower()
    assert "4,060" in html  # known fixture total, formatted
    # No external assets: no http(s) src/href references.
    assert "src=\"http" not in html and "href=\"http" not in html
    assert "<link" not in html


def test_render_report_without_usage(project_tree):
    audit = audit_context(project_tree)
    html = render_report(audit, None)
    assert "Session-log usage" not in html
    assert "CLAUDE.md" in html


def test_cli_context(project_tree, capsys):
    rc = main(["context", str(project_tree)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Context tax" in out
    assert "CLAUDE.md" in out


def test_cli_usage_fixture(logs_dir, capsys):
    rc = main(["usage", "--dir", str(logs_dir)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "4,060" in out
    assert "claude-sonnet-4-5" in out


def test_cli_usage_stub_agent(capsys):
    rc = main(["usage", "--agent", "codex"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Not yet supported" in out


def test_cli_report_writes_file(project_tree, tmp_path, capsys):
    out_file = tmp_path / "report.html"
    rc = main(["report", "--path", str(project_tree), "--out", str(out_file)])
    capsys.readouterr()
    assert rc == 0
    assert out_file.exists()
    assert out_file.stat().st_size > 500


def test_cli_context_missing_path(capsys):
    rc = main(["context", "/definitely/not/a/real/path/xyz"])
    assert rc == 2
