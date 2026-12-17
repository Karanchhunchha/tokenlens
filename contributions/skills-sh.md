# Notes — skills.sh listing (no submission exists to file)

**Directory:** https://skills.sh (Vercel's open Agent Skills directory)
**How it works (checked 2026-12-01):** skills.sh / the `skills` CLI use
**GitHub as the registry**. There is no submission form and nothing to
upload: any public GitHub repository containing a `SKILL.md` is a valid
skill source, installable with `npx skills add`, and the directory
indexes skills from public repos. Visibility grows with installs.

## Our layout (already in place)

- Skill file: `skills/tokenlens/SKILL.md` in this repo
  (folder name `tokenlens` matches the frontmatter `name: tokenlens`,
  as the Agent Skills format requires).

## Install commands (valid once the repo is public)

```bash
# Discover and install skills from the repo:
npx skills add Karanchhunchha/tokenlens

# Or target this skill directly by path:
npx skills add https://github.com/Karanchhunchha/tokenlens/tree/main/skills/tokenlens

# Sanity-check discovery without installing:
npx skills add Karanchhunchha/tokenlens --list
```

## Needs before this is "listed"

1. **Public repo live** at https://github.com/Karanchhunchha/tokenlens
   — that is the only hard requirement.
2. After the push, run the `--list` command above to confirm the
   `tokenlens` skill is discovered from `skills/tokenlens/SKILL.md`,
   then do one real install into a scratch project and confirm the
   skill lands in `.claude/skills/tokenlens/` (or `.agents/skills/`).
3. No account, fee or review step is involved on our side.
