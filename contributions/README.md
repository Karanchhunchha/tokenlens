# Contribution drafts — prepared, NOT submitted

Everything in this folder is a local draft for Phase 2 distribution.
Nothing here has been submitted anywhere. The GitHub repo does not
exist yet; repo creation and all submissions are Muse's step (see
`../STATUS.md` for the exact remaining checklist).

| Draft | Target | File |
|---|---|---|
| MCP Registry `server.json` | registry.modelcontextprotocol.io via `mcp-publisher` | `mcp-registry-server.json` + `mcp-registry.md` |
| awesome-mcp-servers PR entry | punkpeye/awesome-mcp-servers, "🛠️ Developer Tools" | `awesome-mcp-servers.md` |
| awesome-claude-skills PR | ComposioHQ/awesome-claude-skills, "Development" | `awesome-claude-skills.md` |
| skills.sh listing notes | skills.sh (GitHub-indexed, no submission form) | `skills-sh.md` |

## The one blocker that touches several drafts

The name **`tokenlens` on PyPI is taken** by an unrelated SDK
(v0.2.0, released 2026-03-10; checked 2026-12-01). Consequences:

- `pip install tokenlens` installs someone else's package — the README
  and SKILL.md already warn about this and give the GitHub install.
- The MCP Registry draft's package `identifier` is a placeholder until
  Karan chooses the PyPI distribution name for this project.
- The PyPI upload itself needs Karan's own PyPI account.
