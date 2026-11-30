# Marketing Library

Summaries of the marketing and sales videos, books, articles and audio we study: 166 notes in 9 themes.
Each note has a summary, the key takeaways, the one lesson, and how to apply it, with a link to the original where there is one.

- Browse by [format](by-format.md) (videos, books, articles, audio) or by [author](by-author.md).
- Look up terms like CAC, LTV and AOV in the [glossary](glossary.md).
- Ask Claude about it: clone the repo, run `claude` in the folder, and ask a question. See [Using it with Claude](#using-it-with-claude).

## Themes

- [Offers and Pricing](library/offers-and-pricing/README.md) (26): What to sell, what to charge, free offers, upsells, guarantees and money models.
- [Sales](library/sales/README.md) (15): Closing, negotiation, sales calls, enterprise deals and sales teams.
- [Ads and Lead Generation](library/ads-and-lead-gen/README.md) (19): Paid ads, funnels, cold outreach, referrals, affiliates and getting leads.
- [Content and Social](library/content-and-social/README.md) (10): Organic content, social media, email newsletters and giving value before selling.
- [Copywriting](library/copywriting/README.md) (19): Headlines, sales letters, VSLs, landing pages and writing that sells.
- [Brand and Positioning](library/brand-and-positioning/README.md) (15): Brand voice, naming, story, proof, trust and standing out.
- [Product Growth](library/product-growth/README.md) (28): How apps and games keep users, price, and make money, learned by taking them apart.
- [Scaling and Operations](library/scaling-and-ops/README.md) (22): Growing revenue and margin, unit economics, hiring, delegation and systems.
- [Mindset](library/mindset/README.md) (12): Focus, consistency, goals and the habits behind the work.

## Using it with Claude

```sh
git clone https://github.com/whoiscarlo/marketing-library.git
cd marketing-library
claude
```

Then ask things like "How should I price a free offer?" or "Write 5 ad hooks for a dentist using the copywriting notes."
[CLAUDE.md](CLAUDE.md) tells Claude to answer from these notes and name the notes it used.

Two skills load on their own when Claude runs in this folder:

- [summarize-content](.claude/skills/summarize-content/SKILL.md) turns a video, podcast, article or book into a new note.
- [publish-to-library](.claude/skills/publish-to-library/SKILL.md) checks the notes, rebuilds these index pages, commits and pushes. Pushing needs write access, so use it on your own fork.

Notes are summaries in our own words with a link to the original. Transcripts and full texts are never stored here.
