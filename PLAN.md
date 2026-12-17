# TokenLens — Plan

## Product

A cross-agent **token & context auditor** for AI coding agents. One command
shows where your tokens are wasted:

1. **Context tax** — the always-loaded files (CLAUDE.md, AGENTS.md, Cursor
   rules, SKILL.md files, MCP configs) that are read into *every* session,
   measured per file.
2. **Usage attribution** — what past sessions actually consumed, aggregated
   per project / day / model from local logs.
3. **A shareable HTML waste report** — one self-contained file with the
   findings and rule-based, measured fixes. The report is the artefact
   people screenshot and share ("my CLAUDE.md costs me N tokens a session").

Local-only, zero API key, privacy-first: nothing leaves the machine.

## Why now (evidence)

From the Dec 2026 research report
(`~/workspace/research_notes/github-viral-dev-tool-next-big-repo-20261201-1817/report.md`):

- "Excessive token consumption" rose from the #9 to the #3 developer
  complaint (9.1% → 13.7%) across 66,320 labelled Reddit posts
  (Aug 2025–Sep 2026) — the fastest-rising pain in the category.
- Token-compression tools (Caveman ~90k stars, RTK ~71k) proved developers
  star pure cost tools — but they compress *after* the fact. Nobody owned
  **cross-agent attribution**: which MCP server, skill, hook or file caused
  the spend.
- Breakout repos share mechanics TokenLens is built around: one-line
  install, value in <5 minutes, a copyable/shareable artefact, and shipping
  in multiple formats (CLI + MCP server + Skill) for registry surface.

## Differentiation (competitor check, Dec 2026)

Checked against the current leader, **ccusage** (ccusage.com, Socket,
OpenUsage docs):

- ccusage is a mature usage tracker: it reads session logs from **20+
  agent CLIs** (Claude Code, Codex, OpenCode, Gemini CLI, Copilot CLI and
  more) and reports tokens + estimated USD cost by day/week/month/session.
  On *usage totals*, it is ahead of TokenLens and TokenLens does not try
  to out-count it.
- What ccusage does **not** do — and TokenLens does:
  1. **Audit the context files themselves.** ccusage never opens your
     CLAUDE.md, AGENTS.md, Cursor rules, SKILL.md files or MCP configs.
     TokenLens measures each one and names the top offenders.
  2. **Attribute the recurring tax to its cause** — duplicated instruction
     files, oversized skills, MCP server count — with measured fix
     suggestions ("up to ~X tokens per session", X = real file size).
  3. **Produce a shareable HTML waste report** designed to be screenshotted
     and posted, not just a terminal table.

Positioning in one line: **ccusage tells you what you spent; TokenLens
tells you what to cut.** claude-mem dashboards overlap on memory views but
do not audit context files across agents either.

## Phase 1 (built)

- `tokenlens context [PATH] [--home]` — context audit (see README)
- `tokenlens usage [--dir] [--agent]` — Claude Code JSONL usage;
  Codex/Cursor/Gemini are explicit "not yet supported" stubs
- `tokenlens report` — self-contained HTML report
- pytest suite with synthetic fixtures; demo outputs in `examples/`
- Token counting: tiktoken `cl100k_base`, labelled; chars/4 fallback,
  labelled as estimate

## Phase 2 — distribution (approved, sequenced after Phase 1)

- [x] MCP server mode: `tokenlens mcp` / `tokenlens-mcp` (stdio),
      exposing `audit_context`, `audit_usage` and `generate_report`
      as MCP tools — built and handshake-tested locally
- [x] Claude Code Skill packaging (`skills/tokenlens/SKILL.md` in-repo)
      → ready for skills.sh indexing once the repo is public
- [x] Submission drafts prepared locally in `contributions/`
      (awesome-mcp-servers entry, awesome-claude-skills entry, MCP
      Registry `server.json`, skills.sh notes) — none submitted
- [ ] GitHub repo creation + push (Muse's step; local git repo is
      initialised and committed, push-ready)
- [ ] PyPI release so `uvx` / `pipx install` work — **blocked on a
      name decision: `tokenlens` on PyPI is taken by an unrelated SDK**
      (checked 2026-12-01); needs a distinct distribution name and
      Karan's own PyPI account
- [ ] Official MCP Registry listing (via `mcp-publisher`) — draft
      `server.json` ready; needs the PyPI name above + the published
      package carrying the `mcp-name:` README marker
- [ ] PRs: punkpeye/awesome-mcp-servers (needs the repo's Glama
      listing + README backlink first), ComposioHQ/awesome-claude-skills
- [ ] Codex + OpenCode log parsers (formats verified against docs first)
- [ ] Launch: README GIF, Show HN + Reddit + Product Hunt in one 24–48h
      window, after seeding an initial audience via the listings above
- [ ] CI badge / `--fail-over <tokens>` check for context budgets

## Phase 3 — skillvet mode

- `tokenlens vet` (skillvet): explain-and-fix safety checks for Skills +
  MCP configs + hooks — risky lines shown with a safe rewrite, not just a
  score (the gap left by score-first scanners; a cited study of 42,447
  skills found 26.1% with ≥1 vulnerability). Deterministic rules first,
  no LLM scoring.

## Risks

- Log formats change without notice → parsers are defensive and
  version-labelled; failures degrade to "no records found", never a crash.
- Platform absorption (agents may build cost dashboards natively) → the
  moat is cross-agent neutrality + the context-file audit, which a single
  vendor has no incentive to build for competitors' files.
- Star counts are a lottery (median indie repo: ~26 stars) → the project
  is designed so even a modest outcome is portfolio proof: real tests,
  real numbers, registry listings.
