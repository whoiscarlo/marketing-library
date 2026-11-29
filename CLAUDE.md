# Marketing Library

This repo is a library of marketing and sales knowledge: summaries of videos, books, articles and podcasts, written as study notes. When someone asks a marketing, sales, pricing, copywriting or growth question here, answer it from these notes first.

## Where things are

- `README.md`: every theme, with a one-line description and a note count.
- `library/<theme>/README.md`: every note in that theme, with author, length and a link to the original.
- `by-author.md` and `by-format.md`: the same notes grouped by who made them and by format (video, book, article).
- `glossary.md`: terms like CAC, LTV, AOV and ROAS, in plain words with worked numbers.
- Each note has frontmatter (`format`, `author`, `source`, `tags`) and the sections Summary, Takeaways, Lesson and "How to apply it".

## How to answer a question

1. Find the notes that fit: read the theme README that matches the question, and search the notes (`grep -ril "<term>" library`) for its key words and tags.
2. Read the matching notes in full before answering. Most questions touch 2 to 5 notes across themes; pricing, for example, shows up in offers-and-pricing, sales and scaling-and-ops.
3. Answer in plain words, and name the notes you used: their titles, with the file paths, and the `source` link when there is one.
4. If the notes disagree, say so and say who holds each view.
5. If the library has nothing on the question, say that first. Then answer from general knowledge, clearly labeled as not from the library.

Never invent a number, quote or claim and credit it to a note or an author. If a note says "he says he grew it to $10M", keep it as his claim.

## Adding to the library

- Use the `summarize-content` skill to turn new content into a note, and `publish-to-library` to check and push it. Both are in `.claude/skills/`.
- The repo is public. Never add transcripts, full copied texts, local file paths or private business details. `python3 scripts/library.py check` lists anything that is not ready.
- Never commit notes by hand: `python3 scripts/library.py publish` cleans, checks, rebuilds the indexes, commits and pushes.
- Changes to `scripts/`, `.claude/`, `CLAUDE.md` or `.gitignore` are code: make them on a branch, review them, then merge.

## Writing rules

Plain words, short sentences. No em dashes or en dashes; write ranges as "20 to 35%".
