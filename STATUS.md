# TokenLens — Status

_Last updated: 2026-12-01 (Phase 2 build — submission-ready, nothing submitted)_

## Phase 1: COMPLETE

### What works (verified by running it)

| Piece | State | Evidence |
|---|---|---|
| `tokenlens context` | ✅ works | Fixture + real `~/workspace` runs saved in `examples/` |
| `tokenlens usage` (Claude Code) | ✅ works | Fixture logs aggregate to the exact known totals |
| `tokenlens usage --agent codex/cursor/gemini` | ⚠️ honest stub | Prints "Not yet supported…" (formats unverified — see below) |
| `tokenlens report` | ✅ works | `examples/report-fixture.html` — one file, inline CSS, no external assets |
| Token counting | ✅ tiktoken `cl100k_base` | Installed cleanly in the project venv; chars/4 fallback exists and is labelled `chars/4-estimate` wherever counts surface |
| Privacy guard for `~/.claude.json` | ✅ names only | Unit-tested with a fake file containing a secret value: only server names come out |

### Tests

**27 passed, 0 failed** (`pytest`, real run, 2026-12-01). Fixtures are
synthetic with known values: a project tree whose CLAUDE.md/AGENTS.md are
byte-identical duplicates, and JSONL logs whose aggregates are known
exactly (3 records → 800 in / 230 out / 30 cache-create / 3,000 cache-read
/ 4,060 total), including one malformed line that must be skipped.

### Real demo outputs (`examples/`)

- `demo-fixture.txt` — context + usage + report runs on the fixture tree:
  context tax **235 tokens/session across 6 files**, 2 MCP servers,
  duplicate-file finding fired correctly.
- `demo-workspace-context.txt` — real audit of `~/workspace`:
  **908 context files, ~2,643,139 tokens total**, 15 MCP server entries.
  Caveat: `~/workspace` holds many vendored/cloned repos, so this counts
  every nested SKILL.md in the tree — an extreme case, kept because it is
  a real run, labelled as such in the README.
- `report-fixture.html` — the shareable report rendered from the fixture
  audit + fixture logs (via the Python API, so both sections are present;
  on a machine with real Claude Code logs, `tokenlens report` includes
  usage automatically).

### Known limitations / honest notes

- **Claude Code JSONL schema is not a stable public contract.** The parser
  is defensive: it recursively searches each record for a nested `usage`
  dict and reads whichever known fields exist; malformed lines are skipped
  and counted. If Anthropic changes the format, TokenLens degrades to
  fewer records, not wrong numbers.
- **Codex / Cursor / Gemini parsers are stubs.** Their local log formats
  were not grounded in verifiable documentation during Phase 1, so the
  CLI reports "not yet supported" instead of pretending. Slated for
  Phase 2, docs-first.
- MCP "cost" is a **count of configured servers**, not a measured schema
  token cost — per-server schema measurement is a Phase 2 item. The
  report says exactly this.
- The context scan is recursive: in a tree of vendored repos it counts
  nested projects' files too (see the workspace caveat above).

### Not done in Phase 1 (by design)

No GitHub repo creation, no PyPI publishing, no registry/awesome-list
submissions — that is Phase 2 (approved by Karan, sequenced after this
working build).

## Phase 2: SUBMISSION-READY (built locally — nothing submitted)

### MCP server mode ✅ (verified by a real stdio handshake test)

- `tokenlens mcp` / `tokenlens-mcp` runs an MCP server over stdio using
  the official `mcp` Python SDK (optional extra `tokenlens[mcp]`;
  installed cleanly in the project venv — mcp 2.3.0; the code supports
  both the 2.x `MCPServer` and 1.x `FastMCP` APIs). Tools:
  `audit_context(path, include_home)`, `audit_usage(dir)`,
  `generate_report(path, out, include_home)` — all reuse the CLI's
  audit code and return JSON summaries.
- Evidence: `tests/test_mcp.py` spawns the real server as a subprocess
  and drives it with the SDK's own client — initialize (server name
  `tokenlens`), tools/list (exactly the 3 tools), and one call per tool
  against the fixtures, asserting the known fixture numbers over the
  wire (usage totals: 3 records / 4,060 tokens). **Full suite: 34
  passed, 0 failed** (real `pytest` run, 2026-12-01; Phase 1's 27 plus
  7 new MCP tests).

### Skill packaging ✅

- `skills/tokenlens/SKILL.md` — Agent Skills format (frontmatter
  `name` + `description`, per the anthropics/skills / agentskills.io
  spec; folder name matches the skill name, description 509/1024
  chars, machine-validated locally). It teaches an agent to drive the
  **installed CLI** (with install commands) and states the honest
  limits; it bundles no auditing code of its own. Ready for skills.sh
  indexing the moment the repo is public.

### PyPI name: `tokenlens` is TAKEN ⚠️

Checked on PyPI (2026-12-01): `tokenlens` is an unrelated product
("TokenLens Python SDK", a cloud LLM-spend SDK; latest release 0.2.0,
2026-03-10). Consequences, all recorded where they matter:

- `pip install tokenlens` would install the wrong package — the
  README and SKILL.md now say so and give the GitHub install instead.
- The Phase 2 PyPI release needs a **distinct distribution name**
  (Karan's decision) and Karan's own PyPI account. The Python import
  package and repo name are unaffected.

### Contribution drafts ✅ (local only, in `contributions/`)

- `mcp-registry-server.json` + `mcp-registry.md` — Official MCP
  Registry draft (`io.github.Karanchhunchha/tokenlens`); locally
  checked against the documented schema rules (name regex, ≤100-char
  description, version consistency). Package `identifier` is a
  placeholder pending the PyPI name decision.
- `awesome-mcp-servers.md` — exact one-line entry for the
  "🛠️ Developer Tools" section, in that repo's current format
  (owner/repo + Glama badge + 🐍 🏠 + description), with its
  Glama-backlink prerequisite noted.
- `awesome-claude-skills.md` — README entry text + the skill-folder
  change, branch and commit-message conventions for
  ComposioHQ/awesome-claude-skills ("Development" category).
- `skills-sh.md` — skills.sh needs no submission: GitHub is the
  registry; notes record the `npx skills add` commands and the
  post-push verification step.
- `README.md` in that folder indexes the drafts and the PyPI blocker.

### Staged payload (exactly what will be pushed to GitHub)

```
.gitignore
CHANGELOG.md
LICENSE
PLAN.md
README.md
STATUS.md
contributions/README.md
contributions/awesome-claude-skills.md
contributions/awesome-mcp-servers.md
contributions/mcp-registry-server.json
contributions/mcp-registry.md
contributions/skills-sh.md
examples/demo-fixture.txt
examples/demo-workspace-context.txt
examples/fixture-logs/-home-user-proj-a/session1.jsonl
examples/fixture-project/.cursor/rules/style.mdc
examples/fixture-project/.cursorrules
examples/fixture-project/.mcp.json
examples/fixture-project/AGENTS.md
examples/fixture-project/CLAUDE.md
examples/fixture-project/skills/demo-skill/SKILL.md
examples/report-fixture.html
pyproject.toml
skills/tokenlens/SKILL.md
src/tokenlens/__init__.py
src/tokenlens/agents.py
src/tokenlens/cli.py
src/tokenlens/context_audit.py
src/tokenlens/findings.py
src/tokenlens/mcp_server.py
src/tokenlens/report.py
src/tokenlens/tokens.py
src/tokenlens/usage.py
tests/conftest.py
tests/test_context.py
tests/test_mcp.py
tests/test_report_and_cli.py
tests/test_tokens.py
tests/test_usage.py
```

A local git repo is initialised with this payload as the initial
commit (author: Karan Chhunchha). No remote is configured and nothing
has been pushed anywhere. README badges: none added — the only badge
this project will carry (Glama) does not resolve until the listing
exists, so it is staged in the contribution draft instead of the
README.

### Remaining checklist — for Muse (in order)

1. Create the public GitHub repo `Karanchhunchha/tokenlens` and push
   this payload (local `main` is ready; no remote set yet).
2. Verify skills.sh discovery: `npx skills add Karanchhunchha/tokenlens --list`
   shows the `tokenlens` skill; do one real install into a scratch
   project.
3. Get the Glama listing for the repo (Glama indexes public MCP
   repos); then add the Glama badge/backlink section to the README
   (format in `contributions/awesome-mcp-servers.md`) and push that
   README update — required before the awesome-mcp-servers PR can merge.
4. Submit the awesome-mcp-servers PR using
   `contributions/awesome-mcp-servers.md` (one line, Developer Tools
   section, alphabetical; mention the Glama backlink in the PR body).
5. Submit the awesome-claude-skills PR using
   `contributions/awesome-claude-skills.md` (branch `add-tokenlens`,
   commit `Add TokenLens skill`).
6. PyPI (needs Karan): he picks the distinct distribution name and
   uploads from his own PyPI account; the uploaded version's README
   must contain `<!-- mcp-name: io.github.Karanchhunchha/tokenlens -->`.
7. MCP Registry: replace the placeholder `identifier` in
   `contributions/mcp-registry-server.json` with the published PyPI
   name, copy it to the repo root as `server.json`, then
   `mcp-publisher login github` → `mcp-publisher validate` →
   `mcp-publisher publish` (Karan's GitHub auth).
8. Launch (after the listings above seed an audience): README demo
   GIF, Show HN + Reddit + Product Hunt in one 24–48h window.
