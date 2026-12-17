---
name: tokenlens
description: Audit where an AI coding agent's tokens are wasted — the always-loaded context files (CLAUDE.md, AGENTS.md, Cursor rules, SKILL.md files, MCP configs) charged to every session, and the token usage in past Claude Code session logs — and generate a shareable HTML waste report with measured fixes. Use when the user asks why sessions are expensive, what their context costs per session, which instruction files, skills or MCP servers to trim, or wants a token audit, context audit or waste report for a project.
---

# TokenLens — token & context waste audit

TokenLens is a local-only CLI that measures two things:

1. **Context tax** — the tokens in files your agent loads into *every*
   session (CLAUDE.md, AGENTS.md, `.cursorrules`, `.cursor/rules/**`,
   SKILL.md files, MCP configs), per file, including byte-identical
   duplicates you are paying for twice.
2. **Usage** — input/output/cache tokens from local Claude Code session
   logs, aggregated per project, per day and per model.

It then writes a self-contained HTML report with rule-based, measured
fixes ("up to ~X tokens per session", where X is a real file size — never
an invented percentage).

## Prerequisite: the TokenLens CLI

This skill drives the installed `tokenlens` command; it bundles no
auditing code of its own. Check it exists:

```bash
tokenlens --help
```

If it is missing, install it (pick one):

```bash
pip install git+https://github.com/Karanchhunchha/tokenlens
# or, from a local clone of the repo:
pip install .
# MCP server mode additionally needs the optional extra:
pip install "tokenlens[mcp] @ git+https://github.com/Karanchhunchha/tokenlens"
```

Note: the `tokenlens` package on PyPI is an unrelated SDK — do not
`pip install tokenlens`; use the GitHub install above.

## When to use

- "Why are my sessions so expensive?" / "Where are my tokens going?"
- "How much context does this project load per session?"
- "Which of my CLAUDE.md / skills / MCP servers should I trim?"
- "Make me a token waste report I can share."

## Commands

Run from the project directory unless a path is given:

```bash
# 1. Context audit — per-file token counts, MCP server count, top findings
tokenlens context [PATH]
tokenlens context --home     # also audit ~/.claude, ~/.cursor and the
                             # MCP server NAMES in ~/.claude.json (names
                             # only — config values are never read out)

# 2. Usage summary — Claude Code session logs (~/.claude/projects)
tokenlens usage [--dir PATH] [--agent claude]

# 3. Shareable report — one self-contained HTML file
tokenlens report [--out tokenlens-report.html] [--path PATH] [--home]
```

## Interpreting the output

- **Context tax** is charged to *every* session, so a 10,000-token
  CLAUDE.md costs 10,000 tokens before any work starts, every time.
- Findings are ordered high → info. A "Duplicated instruction files"
  finding means two files are byte-identical (e.g. CLAUDE.md copied to
  AGENTS.md); keeping one canonical copy saves the full measured size.
- MCP "cost" in this version is a **count of configured servers**, not a
  measured per-server schema cost — say so when reporting it.
- Token counts use tiktoken (`cl100k_base`) as a reproducible proxy, not
  any vendor's exact tokenizer; if the output says `chars/4-estimate`,
  the counts are estimates and must be described as such.

## Alternative: MCP tools

If TokenLens is registered as an MCP server (`tokenlens mcp`, stdio),
the same audits are available as tools — `audit_context(path,
include_home)`, `audit_usage(dir)` and `generate_report(path, out,
include_home)` — returning JSON summaries. Prefer the tools when they
are already connected; prefer the CLI otherwise.

## Honest limits to state when reporting results

- Usage parsing supports **Claude Code logs only**; Codex / Cursor /
  Gemini report "not yet supported" — never present their usage as zero.
- Nothing is uploaded: TokenLens reads local files and logs only, and
  needs no API key. `~/.claude.json` contributes MCP server *names* only.
