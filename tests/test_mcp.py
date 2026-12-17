"""MCP server mode tests.

Two layers:
  * unit tests of the SDK-independent tool logic (dict results), and
  * a real stdio handshake test: spawn `tokenlens mcp` as a subprocess,
    connect with the MCP SDK's own client, initialize, list tools and
    call all three tools against the synthetic fixtures.

The whole module is skipped when the optional `mcp` package is absent.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("mcp", reason="optional 'mcp' package not installed")

from tokenlens.cli import build_parser
from tokenlens.mcp_server import (
    audit_context_result,
    audit_usage_result,
    generate_report_result,
)


# ---------------------------------------------------------------------------
# Unit tests: tool logic
# ---------------------------------------------------------------------------

def test_audit_context_result_matches_fixture(project_tree: Path):
    result = audit_context_result(str(project_tree))
    assert result["file_count"] == 6
    assert result["total_mcp_servers"] == 2
    paths = [f["path"] for f in result["files"]]
    assert "CLAUDE.md" in paths and "AGENTS.md" in paths
    # Total is the sum of the per-file counts — no invented numbers.
    assert result["total_context_tokens_per_session"] == sum(
        f["tokens"] for f in result["files"]
    )
    assert result["total_context_tokens_per_session"] > 0
    titles = [f["title"] for f in result["findings"]]
    assert any("Duplicated instruction files" in t for t in titles)


def test_audit_context_result_missing_path_raises(tmp_path: Path):
    with pytest.raises(ValueError):
        audit_context_result(str(tmp_path / "does-not-exist"))


def test_audit_usage_result_exact_fixture_totals(logs_dir: Path):
    result = audit_usage_result(str(logs_dir))
    t = result["totals"]
    # Known fixture totals (see tests/conftest.py).
    assert t["records"] == 3
    assert t["input_tokens"] == 800
    assert t["output_tokens"] == 230
    assert t["cache_creation_input_tokens"] == 30
    assert t["cache_read_input_tokens"] == 3000
    assert t["total_tokens"] == 4060
    assert result["files_read"] == 2
    assert result["lines_skipped"] == 1
    assert set(result["by_project"]) == {"-home-user-proj-a", "-home-user-proj-b"}


def test_audit_usage_result_empty_dir(tmp_path: Path):
    result = audit_usage_result(str(tmp_path))
    assert result["totals"]["records"] == 0
    assert result["totals"]["total_tokens"] == 0


def test_generate_report_result_writes_html(project_tree: Path, tmp_path: Path):
    out = tmp_path / "nested" / "report.html"
    result = generate_report_result(str(project_tree), str(out))
    assert out.exists()
    assert "TokenLens" in out.read_text(encoding="utf-8")
    assert result["report_path"] == str(out)
    assert result["file_count"] == 6
    assert result["context_tax_tokens_per_session"] > 0


def test_cli_parser_has_mcp_subcommand():
    args = build_parser().parse_args(["mcp"])
    assert args.command == "mcp"


# ---------------------------------------------------------------------------
# Stdio handshake test: real subprocess, real MCP client
# ---------------------------------------------------------------------------

async def _handshake(project_tree: Path, logs_dir: Path, out_html: Path) -> dict:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "tokenlens.cli", "mcp"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            listed = await session.list_tools()
            names = sorted(t.name for t in listed.tools)

            async def call(name: str, arguments: dict) -> dict:
                res = await session.call_tool(name, arguments)
                assert not getattr(res, "isError", False), f"{name} returned an error"
                texts = [c.text for c in res.content if hasattr(c, "text")]
                assert texts, f"{name} returned no text content"
                return json.loads(texts[0])

            context = await call("audit_context", {"path": str(project_tree)})
            usage = await call("audit_usage", {"dir": str(logs_dir)})
            report = await call(
                "generate_report",
                {"path": str(project_tree), "out": str(out_html)},
            )
            # mcp 1.x exposes `serverInfo`, mcp 2.x `server_info`.
            info = getattr(init, "serverInfo", None) or getattr(
                init, "server_info", None
            )
            server_name = getattr(info, "name", "") if info is not None else ""
            return {
                "server_name": server_name,
                "tools": names,
                "context": context,
                "usage": usage,
                "report": report,
            }


def test_mcp_stdio_handshake(project_tree: Path, logs_dir: Path, tmp_path: Path):
    out_html = tmp_path / "mcp-report.html"
    result = asyncio.run(
        asyncio.wait_for(
            _handshake(project_tree, logs_dir, out_html), timeout=120
        )
    )
    assert result["server_name"] == "tokenlens"
    assert result["tools"] == ["audit_context", "audit_usage", "generate_report"]

    context = result["context"]
    assert context["file_count"] == 6
    assert context["total_context_tokens_per_session"] > 0
    assert any(
        "Duplicated instruction files" in f["title"] for f in context["findings"]
    )

    usage = result["usage"]
    assert usage["totals"]["records"] == 3
    assert usage["totals"]["total_tokens"] == 4060

    report = result["report"]
    assert report["report_path"] == str(out_html)
    assert out_html.exists()
    assert report["file_count"] == 6
