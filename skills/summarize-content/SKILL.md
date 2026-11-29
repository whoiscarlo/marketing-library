---
name: summarize-content
description: Use when the user gives a marketing or sales video, YouTube URL, podcast, audio file, article URL, PDF book or pasted text and wants it turned into a study note for the marketing library repo, with a summary, takeaways, the one lesson and how to apply it.
---

# summarize-content

Turn one piece of marketing or sales content into a note in this repo's `library/` folder. Then publish it with the `publish-to-library` skill.

Repo root below: `LIB`, the folder that holds `scripts/library.py`.

## The library is public

Every note goes on a public GitHub repo. So:

- **Never paste a transcript, article or book text into the note.** Summarize in your own words. A short quote (one or two sentences) is fine when the wording is the point.
- No local file paths, no private business plans, no customer names that are not already public.
- `scripts/library.py publish` strips any `## Transcript` section and local paths anyway, but write the note clean in the first place.

## 1. Get the text

Keep work files (downloads, transcripts, PDFs, clips) outside `LIB`. Publish refuses to run while any non-note file has changed in the repo.

| Content | How |
|---|---|
| YouTube video, video file, podcast, audio file | If the `study-video` skill is installed, run its `prepare` and `transcribe` steps only (and `split` for a compilation of separate callers), then read `transcript.txt` or `clips/*.txt`. Otherwise use YouTube captions or a local Whisper run. Do not use its `draft` or `publish` steps: those write to the private business-mind repo. |
| Article or blog post URL | Fetch the page (WebFetch, or the firecrawl skill when the page needs JavaScript). |
| PDF book | Read it with the Read tool in page ranges (20 pages per call), or the pdf skill. Read the whole book before writing. |
| Pasted text, X post, newsletter | Use it as given. Ask for the source URL if there is one. |

A compilation of separate callers or clips gets **one note per clip**. One talk with chapters is still one note.

## 2. Pick the theme folder

Pick by what the note mainly teaches, not by who made it. Folders are listed in `THEMES` in `LIB/scripts/library.py`.

| Folder | Put a note here when it is mainly about |
|---|---|
| `offers-and-pricing/` | what to sell, what to charge, free offers, upsells, guarantees, money models |
| `sales/` | closing, negotiation, sales calls, enterprise deals, sales teams |
| `ads-and-lead-gen/` | paid ads, funnels, cold outreach, referrals, affiliates, lead magnets |
| `content-and-social/` | organic content, social posts, email newsletters, giving value before selling |
| `copywriting/` | headlines, sales letters, VSLs, landing pages, ad copy |
| `brand-and-positioning/` | brand voice, naming, story, proof, trust, standing out |
| `product-growth/` | retention, onboarding, paywalls, how apps and games make money |
| `scaling-and-ops/` | revenue and margin, unit economics, hiring, delegation, systems |
| `mindset/` | focus, consistency, goals, habits |

A new theme folder needs a line in `THEMES`, or `library.py` stops with an error. Ask the user before adding one.

## 3. Write the note

File: `LIB/library/<theme>/<Title>.md`. The title is the real question or hook the content answers ("Why Do People Scroll Past My Ad?"), not the video's clickbait title or a show name. Leave out `? : * " < > | \` from the file name (they break clones on Windows); keep them in the `# heading`.

```markdown
---
title: Why Do People Scroll Past My Ad?
format: video
author: Alex Hormozi
source: https://www.youtube.com/watch?v=...
length: 6 min 12 s
speakers: Alex Hormozi, a gym owner from Texas
tags: [ads, hooks, attention]
---

# Why Do People Scroll Past My Ad?

## Summary

Who is speaking and their situation. A Metric | Value table if numbers are given.
**The core diagnosis or argument in bold.** Then the fixes or techniques as a numbered list.
For a book or long talk, the summary can follow its main parts.

## Takeaways

- **Bold one-liner.** One plain sentence explaining it.
(5 to 7 of these. For copywriting, include a short before and after example when the content gives one.)

## Lesson

**The one principle, in bold.** Then the arithmetic or reasoning behind it, in a few sentences.

**How to apply it:** one or two sentences any business could act on this week.
```

Frontmatter fields, one line each (no comments, no multi-line lists):

- `format`: one of video, podcast, audio, book, article, course.
- `author`: who made the original. "Unknown" only when they are truly never named.
- `source`: a public URL. Leave the line out if there is none.
- `length`: videos and audio only.
- `speakers`: optional, for talks with guests or callers.
- `tags`: a one-line list, `[a, b, c]`.

Any other field is dropped when the note is published.

Style model: read `LIB/library/scaling-and-ops/I Do $30M a Year. Why Does It Feel Unprofitable.md` before writing your first note.

Writing rules:

- Plain words, short sentences. Say what to do, not the category it belongs to.
- No em dashes and no en dashes, ever. Write ranges as "20 to 35%".
- Link a term defined in the glossary like `[CAC](../../glossary.md)`. If the content teaches a new term worth keeping, add it to `LIB/glossary.md`.
- "How to apply it" is general advice. Never tie it to one company or product of ours.
- Credit claims to the speaker ("he says he grew it to $10M"), and never invent numbers the content did not give.

## 4. Check and publish

Run `python3 LIB/scripts/library.py check`. It checks each note as it will be published, and lists any that still has TODO, a Peek mention, a dash, a transcript, a local file path, an unconverted `[[link]]`, a bad file name, or is missing `format` or `author`. Fix those, then use the `publish-to-library` skill.

## Report

Say which notes were created (full paths and theme folders), the source of each, and anything you could not read or confirm, such as a speaker who was never named.
