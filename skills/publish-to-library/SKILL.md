---
name: publish-to-library
description: Use when new or edited notes in the marketing library repo are ready and the user wants them committed and pushed to GitHub (whoiscarlo/marketing-library), or says "publish", "upload", "push the notes" or "add it to the library".
---

# publish-to-library

Commit and push finished notes in the marketing library repo. One script does the whole job, so the indexes and the safety cleaning never get skipped.

Repo root below: `LIB` (on the owner's Mac: `/Users/darknyte/code/APPS/marketing-library`).

## Steps

1. `git -C LIB status --short` to see what changed. If a change is not a note you or the user made (another session, a stray file), ask before publishing it.
2. `python3 LIB/scripts/library.py check`. Fix every note it lists, then run it again until it prints nothing.
3. `python3 LIB/scripts/library.py publish`. Add `--message "docs: ..."` to set the commit subject; the default names the new notes.

`publish` does this, in order:

- **Cleans** every note: removes `## Transcript` sections, frontmatter lines with local file paths, and Obsidian `[[links]]` (glossary links become real links).
- **Checks** every note again and stops if any is not ready.
- **Rebuilds** `README.md`, `by-format.md`, `by-author.md` and each theme's `README.md`.
- **Commits** everything, pulls with rebase, and pushes to `main`.

## Rules

- Never commit notes by hand with `git commit`. The indexes go stale and the cleaning is skipped.
- Changes to `scripts/` or `skills/` are code, not notes: commit those on a branch and get them reviewed before they reach `main`.
- If `pull --rebase` hits a conflict, stop and show the user the conflicting files. Do not force-push.
- "Nothing to publish" means GitHub already has everything. Say so plainly.

## Report

The commit line `publish` printed, each note added or changed (path and theme), and anything you left out.
