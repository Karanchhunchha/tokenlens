# Draft — Official MCP Registry listing (NOT submitted)

**File:** `mcp-registry-server.json` in this folder — the exact
`server.json` to place at the repo root at publish time.
**Target:** registry.modelcontextprotocol.io, via `mcp-publisher`.

## Format basis (checked 2026-12-01)

- Schema: `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`
- Field rules verified from the registry docs/guides:
  - `name` must match `^[a-zA-Z0-9.-]+/[a-zA-Z0-9._-]+$`; the
    `io.github.<username>/*` namespace is proven by GitHub login.
  - `description` is hard-capped at **100 characters** (ours: 87).
  - `version` in `server.json` must equal the version inside
    `packages[]`, which must equal the published package version.
  - Package ownership is proven by a marker in the package: for PyPI,
    an `mcp-name:` line in the README (the README becomes the PyPI
    long description).

Locally verified: the draft parses as JSON, the name matches the
registry regex, the description is within the cap, and the version
fields agree. It has **not** been run through `mcp-publisher validate`
(server-side) — that happens at publish time.

## Needs before submission

1. **PyPI name decision (BLOCKER).** The name `tokenlens` on PyPI is
   taken by an unrelated SDK (v0.2.0, released 2026-03-10 — checked
   2026-12-01). `packages[0].identifier` is therefore the placeholder
   `TOKENLENS-PYPI-NAME-TBD`. Karan must choose the distribution name
   this project will publish under on PyPI; the identifier and the
   published package name must match exactly.
2. **Package live on PyPI first.** The registry checks the referenced
   package version exists and carries the ownership marker: the
   published version's README (long description) must contain
   `<!-- mcp-name: io.github.Karanchhunchha/tokenlens -->`.
   PyPI upload itself needs Karan's own PyPI account.
3. **GitHub repo public** at https://github.com/Karanchhunchha/tokenlens
   (the `repository.url` in the draft).
4. **Publish steps (Karan's GitHub auth):**
   `mcp-publisher login github` → `mcp-publisher validate` →
   `mcp-publisher publish`. The registry name, once published, cannot
   be renamed — publish a new name instead if it ever changes.
5. Consider adding `runtimeHint` / `packageArguments` to the package
   entry once the PyPI name is fixed, so hosts know the exact command
   (`tokenlens-mcp` / `tokenlens mcp`); the validated minimal shape is
   kept in the draft until then.
