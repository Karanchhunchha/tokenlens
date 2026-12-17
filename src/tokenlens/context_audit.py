"""Audit of always-loaded context: the files an AI coding agent reads
into *every* session before you type a word.

Covers, per the TokenLens spec:
  * CLAUDE.md / AGENTS.md (project root and nested)
  * .cursorrules and .cursor/rules/**
  * SKILL.md files under any ``skills`` directory
  * MCP configs: .mcp.json / mcp.json (project) and, with --home,
    the ``mcpServers`` keys of ~/.claude.json

Privacy rule for ~/.claude.json: that file contains credentials. We parse
it as JSON and read ONLY the names of the top-level ``mcpServers`` keys
(and per-project ``mcpServers`` key names). Values are never read into
output, never printed, never stored.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from .tokens import count_tokens

# Directories never descended into during a scan.
PRUNE_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".tox", "dist", "build", ".next"}

ROOT_CONTEXT_FILES = ("CLAUDE.md", "AGENTS.md", ".cursorrules")
MCP_CONFIG_FILES = (".mcp.json", "mcp.json")


@dataclass
class ContextFile:
    path: str  # path relative to the scanned root, for display
    kind: str  # claude-md | agents-md | cursorrules | cursor-rule | skill | mcp-config
    tokens: int
    chars: int
    sha256: str = ""


@dataclass
class McpServerInfo:
    config_path: str  # display path of the config file the server came from
    server_names: list[str] = field(default_factory=list)

    @property
    def count(self) -> int:
        return len(self.server_names)


@dataclass
class ContextAudit:
    root: str
    files: list[ContextFile] = field(default_factory=list)
    mcp_servers: list[McpServerInfo] = field(default_factory=list)
    method: str = ""

    @property
    def total_tokens(self) -> int:
        return sum(f.tokens for f in self.files)

    @property
    def total_mcp_servers(self) -> int:
        return sum(m.count for m in self.mcp_servers)

    def top_offenders(self, n: int = 5) -> list[ContextFile]:
        return sorted(self.files, key=lambda f: f.tokens, reverse=True)[:n]

    def duplicates(self) -> list[list[ContextFile]]:
        """Groups of files with byte-identical content (e.g. CLAUDE.md and
        AGENTS.md carrying the same text — loaded twice by tools that read
        both)."""
        by_hash: dict[str, list[ContextFile]] = {}
        for f in self.files:
            if f.sha256:
                by_hash.setdefault(f.sha256, []).append(f)
        return [group for group in by_hash.values() if len(group) > 1]


def _classify(rel: Path) -> str | None:
    name = rel.name
    parts = rel.parts
    if name == "CLAUDE.md":
        return "claude-md"
    if name == "AGENTS.md":
        return "agents-md"
    if name == ".cursorrules":
        return "cursorrules"
    if ".cursor" in parts and "rules" in parts:
        return "cursor-rule"
    if name == "SKILL.md" and "skills" in parts:
        return "skill"
    if name in MCP_CONFIG_FILES:
        return "mcp-config"
    return None


def _read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def _mcp_server_names(path: Path) -> list[str]:
    """Server *names* only from an MCP config file. Values are discarded."""
    text = _read_text(path)
    if text is None:
        return []
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    servers = data.get("mcpServers")
    if isinstance(servers, dict):
        return sorted(str(k) for k in servers.keys())
    return []


def claude_json_server_names(path: Path) -> list[str]:
    """Names of MCP servers configured in ~/.claude.json.

    Reads ONLY key names from the top-level ``mcpServers`` object and from
    each project's ``mcpServers`` object. No config values (commands, args,
    env — which may hold secrets) are returned or printed anywhere.
    """
    text = _read_text(path)
    if text is None:
        return []
    try:
        data = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return []
    if not isinstance(data, dict):
        return []
    names: set[str] = set()
    top = data.get("mcpServers")
    if isinstance(top, dict):
        names.update(str(k) for k in top.keys())
    projects = data.get("projects")
    if isinstance(projects, dict):
        for proj in projects.values():
            if isinstance(proj, dict):
                srv = proj.get("mcpServers")
                if isinstance(srv, dict):
                    names.update(str(k) for k in srv.keys())
    return sorted(names)


def audit_context(root: Path, include_home: bool = False) -> ContextAudit:
    """Scan ``root`` (a project directory) for always-loaded context files.

    With ``include_home``, additionally scan the user-level locations:
    ~/.claude/CLAUDE.md, ~/.claude/skills/**, ~/.cursor/rules/** and the
    mcpServers key names of ~/.claude.json.
    """
    from .tokens import counting_method

    audit = ContextAudit(root=str(root), method=counting_method())
    seen: set[Path] = set()

    def add_file(path: Path, display_root: Path) -> None:
        resolved = path.resolve()
        if resolved in seen:
            return
        seen.add(resolved)
        try:
            rel = path.relative_to(display_root)
        except ValueError:
            rel = Path(path.name)
        kind = _classify(rel) or "context"
        text = _read_text(path)
        if text is None:
            return
        tc = count_tokens(text)
        audit.files.append(
            ContextFile(
                path=str(rel),
                kind=kind,
                tokens=tc.tokens,
                chars=len(text),
                sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
            )
        )
        if kind == "mcp-config":
            audit.mcp_servers.append(
                McpServerInfo(config_path=str(rel), server_names=_mcp_server_names(path))
            )

    def scan_tree(base: Path) -> None:
        if not base.exists():
            return
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d not in PRUNE_DIRS]
            for name in filenames:
                p = Path(dirpath) / name
                try:
                    rel = p.relative_to(base)
                except ValueError:
                    continue
                if _classify(rel) is not None:
                    add_file(p, base)

    scan_tree(root)

    if include_home:
        home = Path.home()
        for candidate in (home / ".claude" / "CLAUDE.md", home / ".claude" / "AGENTS.md"):
            if candidate.exists():
                # Display user-level files with a ~/ prefix.
                resolved = candidate.resolve()
                if resolved not in seen:
                    seen.add(resolved)
                    text = _read_text(candidate)
                    if text is not None:
                        tc = count_tokens(text)
                        audit.files.append(
                            ContextFile(
                                path=f"~/.claude/{candidate.name}",
                                kind=_classify(Path(candidate.name)) or "context",
                                tokens=tc.tokens,
                                chars=len(text),
                                sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                            )
                        )
        for sub, kind in ((home / ".claude" / "skills", "skill"), (home / ".cursor" / "rules", "cursor-rule")):
            if not sub.exists():
                continue
            for dirpath, dirnames, filenames in os.walk(sub):
                dirnames[:] = [d for d in dirnames if d not in PRUNE_DIRS]
                for name in filenames:
                    if kind == "skill" and name != "SKILL.md":
                        continue
                    if kind == "cursor-rule" and Path(name).suffix not in (".md", ".mdc"):
                        continue
                    p = Path(dirpath) / name
                    resolved = p.resolve()
                    if resolved in seen:
                        continue
                    seen.add(resolved)
                    text = _read_text(p)
                    if text is None:
                        continue
                    tc = count_tokens(text)
                    audit.files.append(
                        ContextFile(
                            path=f"~/{sub.relative_to(home)}/{p.relative_to(sub)}",
                            kind=kind,
                            tokens=tc.tokens,
                            chars=len(text),
                            sha256=hashlib.sha256(text.encode("utf-8")).hexdigest(),
                        )
                    )
        claude_json = home / ".claude.json"
        if claude_json.exists():
            names = claude_json_server_names(claude_json)
            if names:
                audit.mcp_servers.append(
                    McpServerInfo(config_path="~/.claude.json (names only)", server_names=names)
                )

    audit.files.sort(key=lambda f: f.tokens, reverse=True)
    return audit
