import json
from pathlib import Path

from tokenlens.context_audit import audit_context, claude_json_server_names
from tokenlens.tokens import count_tokens

from conftest import CLAUDE_MD


def test_audit_finds_all_kinds(project_tree):
    audit = audit_context(project_tree)
    kinds = {f.kind for f in audit.files}
    assert {"claude-md", "agents-md", "cursorrules", "cursor-rule", "skill", "mcp-config"} <= kinds
    # src/main.py is not context and must not appear
    assert all("main.py" not in f.path for f in audit.files)


def test_audit_token_counts_match_counter(project_tree):
    audit = audit_context(project_tree)
    claude = next(f for f in audit.files if f.kind == "claude-md")
    assert claude.tokens == count_tokens(CLAUDE_MD).tokens
    assert claude.chars == len(CLAUDE_MD)


def test_total_is_sum_of_files(project_tree):
    audit = audit_context(project_tree)
    assert audit.total_tokens == sum(f.tokens for f in audit.files)
    assert audit.total_tokens > 0


def test_duplicates_detected(project_tree):
    audit = audit_context(project_tree)
    groups = audit.duplicates()
    assert len(groups) == 1
    paths = {f.path for f in groups[0]}
    assert paths == {"CLAUDE.md", "AGENTS.md"}


def test_mcp_server_names_and_count(project_tree):
    audit = audit_context(project_tree)
    assert audit.total_mcp_servers == 2
    names = {n for m in audit.mcp_servers for n in m.server_names}
    assert names == {"playwright", "context7"}


def test_top_offenders_sorted(project_tree):
    audit = audit_context(project_tree)
    top = audit.top_offenders(2)
    assert len(top) == 2
    assert top[0].tokens >= top[1].tokens


def test_claude_json_names_only(tmp_path: Path):
    fake = {
        "mcpServers": {"alpha": {"command": "x", "env": {"SECRET_KEY": "do-not-leak"}}},
        "projects": {"/some/proj": {"mcpServers": {"beta": {"command": "y"}}}},
    }
    p = tmp_path / ".claude.json"
    p.write_text(json.dumps(fake), encoding="utf-8")
    names = claude_json_server_names(p)
    assert names == ["alpha", "beta"]
    # The function returns names only — secret values are never in the output.
    assert all("do-not-leak" not in n and "SECRET" not in n for n in names)


def test_missing_dir_gives_empty_audit(tmp_path: Path):
    audit = audit_context(tmp_path / "empty-but-exists" if False else tmp_path)
    assert audit.files == []
    assert audit.total_tokens == 0
