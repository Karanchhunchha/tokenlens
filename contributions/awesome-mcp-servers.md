# Draft — punkpeye/awesome-mcp-servers PR entry (NOT submitted)

**Target repo:** https://github.com/punkpeye/awesome-mcp-servers
**Section:** `🛠️ Developer Tools` (under "Server Implementations"),
inserted in alphabetical order by owner/repo within that section.
**Change:** one line added to `README.md` — nothing else.

## Exact entry line

```markdown
- [Karanchhunchha/tokenlens](https://github.com/Karanchhunchha/tokenlens) [![Karanchhunchha/tokenlens MCP server](https://glama.ai/mcp/servers/Karanchhunchha/tokenlens/badges/score.svg)](https://glama.ai/mcp/servers/Karanchhunchha/tokenlens) 🐍 🏠 - Cross-agent token & context auditor for AI coding agents: measures the always-loaded context files (CLAUDE.md, AGENTS.md, skills, MCP configs) charged to every session, summarises session-log usage, and generates a shareable HTML waste report. Local-only, no API key.
```

## Format basis (checked 2026-12-01)

From the repo's own `CONTRIBUTING.md` and the live `README.md`:

- Scope: servers with a public GitHub repo that users install and run
  themselves (remote-only servers go to awesome-remote-mcp-servers).
  TokenLens is a local stdio server — it belongs here.
- Entry shape copied from neighbouring entries: `- [owner/repo](url)`
  + Glama score badge (image
  `https://glama.ai/mcp/servers/<owner>/<repo>/badges/score.svg` linked
  to `https://glama.ai/mcp/servers/<owner>/<repo>`) + legend emojis +
  ` - ` + one description.
- Legend: 🐍 = Python codebase, 🏠 = Local Service.
- Guidelines: one server per line, alphabetical order within the
  category, concise and accurate description, follow the existing
  format/capitalisation.

## Needs before submission

1. **Public repo live** at https://github.com/Karanchhunchha/tokenlens.
2. **Glama listing + backlink (hard requirement).** CONTRIBUTING.md
   states PRs must include a backlink to the server's
   https://glama.ai/mcp/servers listing and that backlinks are checked
   before merging. So, in order: (a) the repo gets a Glama listing
   (Glama indexes public MCP repos — confirm the listing exists at
   https://glama.ai/mcp/servers/Karanchhunchha/tokenlens), (b) add a
   Glama section/badge to *our* README linking to that listing,
   (c) mention the backlink in the PR description. The badge URL in
   the entry line above only resolves once the listing exists — do
   not submit before then.
3. **Installable release.** Maintainer guidance expects a real,
   versioned, installable package (our GitHub install + the planned
   PyPI release under its distinct name).
4. Re-check alphabetical neighbours in the Developer Tools section at
   submission time and match capitalisation exactly.
5. Suggested PR title: `Add Karanchhunchha/tokenlens MCP server`.
   One server per PR; expect review to take days to weeks.
