# Changelog

All notable changes to TokenLens are documented here.

## [0.1.0] — 2026-12-01

Initial release (staged for GitHub publication).

### Added

- `tokenlens context` — audit of always-loaded context files
  (CLAUDE.md / AGENTS.md including byte-identical duplicate detection,
  `.cursorrules`, `.cursor/rules/**`, SKILL.md files, MCP configs), with
  per-file token counts and rule-based findings. `--home` also audits
  user-level locations; from `~/.claude.json` only MCP server *names*
  are read, never config values.
- `tokenlens usage` — Claude Code session-log usage (input, output and
  cache tokens) aggregated per project, per day and per model from local
  JSONL logs. Codex / Cursor / Gemini sources are explicit "not yet
  supported" stubs — their log formats were not verifiably documented.
- `tokenlens report` — a single self-contained HTML waste report
  (inline CSS, no external assets) designed to be shared.
- `tokenlens mcp` (also `tokenlens-mcp`) — MCP server mode over stdio
  exposing `audit_context`, `audit_usage` and `generate_report` as
  tools returning JSON summaries. Optional extra: `tokenlens[mcp]`
  (official `mcp` Python SDK; works with mcp 1.x and 2.x).
- Agent Skill packaging: `skills/tokenlens/SKILL.md` (Agent Skills
  format) for skills.sh / Claude Code discovery.
- Token counting with tiktoken (`cl100k_base`), labelled as a proxy;
  a chars/4 fallback exists and is labelled `chars/4-estimate` wherever
  counts surface.
- Test suite: 34 tests (pytest) — synthetic fixtures with known values,
  including a real MCP stdio handshake test (initialize + tools/list +
  all three tools called against fixtures).

### Notes

- Local-only by design: no network calls, no telemetry, no API key.
- The name `tokenlens` on PyPI belongs to an unrelated SDK (checked
  2026-12-01), so this release is distributed via GitHub; a PyPI
  release under a distinct name is planned.
