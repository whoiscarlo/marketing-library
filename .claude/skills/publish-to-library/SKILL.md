---
name: publish-to-library
description: Use when new or edited notes in the marketing library repo are ready and the user wants them committed and pushed to GitHub (whoiscarlo/marketing-library, or the user's own fork of it), or says "publish", "upload", "push the notes" or "add it to the library".
---

# publish-to-library

Commit and push finished notes in the marketing library repo. One script does the whole job, so the indexes and the safety cleaning never get skipped.

Repo root below: `LIB`, the folder that holds `scripts/library.py`.

## Steps

1. `git -C LIB switch main`. Publish runs only on `main`.
2. `python3 LIB/scripts/library.py check`. Fix every file it lists, then run it again until it prints nothing.
3. `python3 LIB/scripts/library.py publish`. Add `--message "docs: ..."` to set the commit subject; the default names the changed notes.

`publish` does this, in order, and stops with a message at the first thing that is wrong:

- **Refuses** if the checkout is not on `main`, or if any file other than a note, `glossary.md` or the index pages has changed. Work files (transcripts, PDFs, videos) must leave the repo; code changes go on a branch for review. It also refuses when a commit waiting to go to GitHub changes anything that is not a note.
- **Pulls** the latest `main` from GitHub, so the index includes everyone's notes.
- **Cleans** every note and the glossary: removes transcript sections, frontmatter fields outside the public list, local `source` paths, image embeds and Obsidian `[[links]]` (glossary links become real links).
- **Checks** the cleaned files and stops if any is not ready.
- **Rebuilds** `README.md`, `by-format.md`, `by-author.md` and each theme's `README.md`.
- **Commits** only notes, the glossary and the index pages, then **pushes** to `origin main`. If an earlier push failed, this run pushes that commit too.

## Rules

- Never commit notes by hand with `git commit`. The indexes go stale and the cleaning is skipped.
- Changes to `scripts/`, `.claude/`, `CLAUDE.md` or `.gitignore` are code: commit them on a branch and get them reviewed before they reach `main`.
- If the pull hits a conflict, stop and show the user the conflicting files. Do not force-push.
- "Nothing to publish" means GitHub already has every note. Say so plainly.

## Report

The commit line `publish` printed, each note added or changed (path and theme), and anything you left out.
