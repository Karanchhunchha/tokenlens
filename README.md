# TokenLens

**See where your AI coding-agent tokens are wasted — before you burn your quota.**

One command audits the context your coding agent loads into *every* session
(bloated `CLAUDE.md` files, duplicated instruction files, heavy skills, MCP
configs) and the tokens your past sessions actually used — then writes a
shareable HTML waste report with concrete, measured fixes.

Local-only. Zero API key. Nothing leaves your machine.

## The problem

"Excessive token consumption" is now one of the fastest-rising complaints
among AI coding-agent users — in an analysis of 66,320 labelled Reddit
complaint posts (Aug 2025–Sep 2026), it climbed from the #9 to the #3 most
common complaint (9.1% → 13.7% of complaints), while "wrong code" fell from
#1 to #7. A fresh session can burn thousands of tokens of always-loaded
context before you type a word — and no tool showed you *which file* caused
it. TokenLens does.

## Install

```bash
# From GitHub:
pip install git+https://github.com/Karanchhunchha/tokenlens

# …or with the MCP server mode included:
pip install "tokenlens[mcp] @ git+https://github.com/Karanchhunchha/tokenlens"

# From a local clone:
git clone https://github.com/Karanchhunchha/tokenlens
cd tokenlens && pip install .
```

> **PyPI note (checked 2026-12-01):** the name `tokenlens` on PyPI
> belongs to an unrelated SDK, so this TokenLens is **not** installed with
> `pip install tokenlens`. Use the GitHub install above; a PyPI release
> under a distinct name is planned.

## Quickstart

```bash
tokenlens context            # audit always-loaded context in this project
tokenlens context --home     # also audit user-level dirs (~/.claude, ~/.cursor)
tokenlens usage              # summarise Claude Code session-log usage
tokenlens report             # write tokenlens-report.html — the shareable report
tokenlens mcp                # run the MCP server (stdio) — see below
```

## MCP server mode

With the `mcp` extra installed, TokenLens runs as a Model Context
Protocol server over stdio, exposing three tools — `audit_context`,
`audit_usage` and `generate_report` — that return JSON summaries of the
same audits the CLI performs:

```bash
tokenlens mcp                # or: tokenlens-mcp
```

Register it in an MCP client config (e.g. `.mcp.json`, Claude Desktop,
Cursor) like any other local server:

```json
{
  "mcpServers": {
    "tokenlens": {
      "command": "tokenlens",
      "args": ["mcp"]
    }
  }
}
```

## Agent Skill

This repo also ships TokenLens as an Agent Skill
([`skills/tokenlens/SKILL.md`](skills/tokenlens/SKILL.md)) that teaches
an agent when and how to run the audits above. Once the repo is public
it can be installed with the skills CLI:

```bash
npx skills add https://github.com/Karanchhunchha/tokenlens/tree/main/skills/tokenlens
```

## What it audits

**Context (the per-session tax)**
- `CLAUDE.md` and `AGENTS.md` — including byte-identical duplicates you're
  paying for twice
- `.cursorrules` and `.cursor/rules/**`
- `SKILL.md` files under any `skills/` directory
- MCP configs (`.mcp.json`, `mcp.json`, and with `--home` the server *names*
  in `~/.claude.json` — names and counts only; config values, which may hold
  secrets, are never read into output or printed)

**Usage (what actually happened)**
- Claude Code session logs (`~/.claude/projects/**/*.jsonl`): input, output
  and cache tokens aggregated per project, per day and per model
- Codex / Cursor / Gemini: **not yet supported** — the CLI says so plainly
  instead of faking it (their local log formats are being verified first)

## Example output

Real output from the bundled fixture project (`examples/fixture-project`):

```
TokenLens context audit — examples/fixture-project
Token counting: tiktoken-cl100k_base

FILE                        KIND             TOKENS
CLAUDE.md                   claude-md            81
AGENTS.md                   agents-md            81
.mcp.json                   mcp-config           43
skills/demo-skill/SKILL.md  skill                17
.cursor/rules/style.mdc     cursor-rule           9
.cursorrules                cursorrules           4

Context tax: ~235 tokens loaded into EVERY session (6 files)
MCP servers configured: 2
  .mcp.json: 2 — context7, playwright

Top findings:
  [medium] Duplicated instruction files: CLAUDE.md, AGENTS.md
  [info] 2 MCP server(s) configured
```

And a real run against a large multi-repo workspace found **908 context
files totalling ~2.64M tokens** of always-loaded material (full output in
`examples/demo-workspace-context.txt`) — most of it skill files inside
vendored repos, which is exactly the kind of invisible bloat TokenLens
exists to surface.

## Honest numbers

- Token counts use **tiktoken (`cl100k_base`)** — a reproducible proxy, not
  any vendor's exact tokenizer. If tiktoken is unavailable, TokenLens falls
  back to a chars/4 estimate and **labels it an estimate** in every output.
- Savings suggestions quote **measured file sizes only** ("up to ~X tokens
  per session", where X is the file's real size). No invented percentages.

## Privacy

TokenLens reads files and logs **on your machine only**. There is no
network call, no telemetry, no API key. `~/.claude.json` is treated as
sensitive: only MCP server *names* are extracted from it.

## How it differs from usage trackers

Tools like ccusage do an excellent job totalling token usage and cost from
session logs (now across many agent CLIs). TokenLens answers the question
they don't: **which of your context files, skills and MCP configs cause
the recurring per-session tax — and what to cut** — and packages the answer
as a shareable HTML report. See `PLAN.md` for the full differentiation.

## Roadmap

- **Phase 1:** context audit + Claude Code usage + HTML report
- **Phase 2 (in progress):** MCP server mode ✅ and Agent Skill packaging
  ✅ (this release); next — Official MCP Registry listing, skills.sh,
  awesome-list submissions, a PyPI release under a distinct name (the
  `tokenlens` name on PyPI is taken by an unrelated SDK), and
  Codex/OpenCode log parsers
- **Phase 3:** `skillvet` mode — explain-and-fix safety checks for skills
  and MCP configs

## License

MIT © Karan Chhunchha
