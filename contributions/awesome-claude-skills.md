# Draft — ComposioHQ/awesome-claude-skills PR (NOT submitted)

**Target repo:** https://github.com/ComposioHQ/awesome-claude-skills
**Model (per that repo's CONTRIBUTING.md, checked 2026-12-01):** skills
are vendored *into* the repo — a PR adds the complete skill folder at
the repository root **and** a README entry in the right category.

## Changes the PR will contain

1. **New folder `tokenlens/`** at the repo root, containing one file:
   `tokenlens/SKILL.md` — an exact copy of this project's
   [`skills/tokenlens/SKILL.md`](../skills/tokenlens/SKILL.md).
2. **One README entry** in the **Development** category (software
   development / technical workflows — the category that already holds
   `artifacts-builder`, `mcp-builder`, `skill-creator`), in
   alphabetical order:

```markdown
- [TokenLens](./tokenlens/) - Audit AI coding-agent token waste: always-loaded context files and Claude Code session usage, with measured fixes and a shareable HTML report.
```

Entry-format rules from their CONTRIBUTING.md: no emojis, consistent
punctuation with a period at the end, exact relative path `./tokenlens/`,
alphabetical within the category.

3. **Branch name:** `add-tokenlens`
4. **Commit message (their convention):** `Add TokenLens skill`
   ("Add" + display name in title case + "skill", no trailing period).

## Needs before submission

1. **Public repo live** at https://github.com/Karanchhunchha/tokenlens —
   the skill drives the `tokenlens` CLI, which users install from that
   repo; the SKILL.md states this prerequisite and the exact install
   commands (including the warning that PyPI's `tokenlens` is an
   unrelated SDK).
2. At submission time, re-check the README around the Development
   category and match the neighbouring entries' exact list format
   (link style/spacing) — list formatting in that repo has changed
   over time.
3. Be ready for the review point that this skill is a thin wrapper
   around an external CLI rather than a self-contained prompt skill:
   that is stated up front in the SKILL.md ("bundles no auditing code
   of its own"), which is the honest description of how it works.
