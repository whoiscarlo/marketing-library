# Marketing Library

Summaries of the marketing and sales videos, books, articles and audio we study: 130 notes in 9 themes.
Each note has a summary, the key takeaways, the one lesson, and how to apply it, with a link to the original where there is one.

- Browse by [format](by-format.md) (videos, books, articles, audio) or by [author](by-author.md).
- Look up terms like CAC, LTV and AOV in the [glossary](glossary.md).
- Add new content with the skills in [skills/](skills/).

## Themes

- [Offers and Pricing](library/offers-and-pricing/README.md) (24): What to sell, what to charge, free offers, upsells, guarantees and money models.
- [Sales](library/sales/README.md) (15): Closing, negotiation, sales calls, enterprise deals and sales teams.
- [Ads and Lead Generation](library/ads-and-lead-gen/README.md) (13): Paid ads, funnels, cold outreach, referrals, affiliates and getting leads.
- [Content and Social](library/content-and-social/README.md) (6): Organic content, social media, email newsletters and giving value before selling.
- [Copywriting](library/copywriting/README.md) (19): Headlines, sales letters, VSLs, landing pages and writing that sells.
- [Brand and Positioning](library/brand-and-positioning/README.md) (14): Brand voice, naming, story, proof, trust and standing out.
- [Product Growth](library/product-growth/README.md) (8): How apps and games keep users, price, and make money, learned by taking them apart.
- [Scaling and Operations](library/scaling-and-ops/README.md) (19): Growing revenue and margin, unit economics, hiring, delegation and systems.
- [Mindset](library/mindset/README.md) (12): Focus, consistency, goals and the habits behind the work.

## Adding to the library

Two Claude Code skills live in [skills/](skills/):

- [summarize-content](skills/summarize-content/SKILL.md) turns a video, podcast, article or book into a note.
- [publish-to-library](skills/publish-to-library/SKILL.md) checks the notes, rebuilds these index pages, commits and pushes.

To use them, link each folder into `~/.claude/skills/`:

```sh
ln -s "$PWD/skills/summarize-content" ~/.claude/skills/summarize-content
ln -s "$PWD/skills/publish-to-library" ~/.claude/skills/publish-to-library
```

Notes are summaries in our own words with a link to the original. Transcripts and full texts are never stored here.
