---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 0 min 56 s
tags: [business-terms, live-ops, ab-testing, dynamic-pricing, mobile-games, reverse-engineering]
---

# How Subway Surfers Changes the Game for Every Player

## Summary

An unnamed creator reverse engineered Subway Surfers to see how, **13 years after launch**, it still makes **over $60 million a year**.

| Metric | Value |
|---|---|
| Revenue claimed | Over $60M a year |
| Player profile checks | Up to 158 |
| Test versions running at once | 112 |
| Price gap between versions | Up to 3x |

**The core finding: the game itself changes depending on how you can make them money.**

1. **A rules engine reads your profile.** It checks up to 158 things: whether you ever paid, how much you spent, hours since your last ad, even whether you have their other games installed.
2. **The rules decide everything.** Shop prices, every ad, which power-ups show up and win, and the max speed of your runs.
3. **Rules change from the server.** They ship as JSON files the game downloads, so they can be rewritten for anyone at any time without an app update.
4. **Constant testing.** 112 versions are being tested on players right now. Every ad watched is logged with how much it earned and which test version the player was on.
5. **Different prices for the same thing.** Depending on your version, the same power-up can cost up to three times as many coins, with no option to watch an ad for it.

These are the creator's claims and are not checked here.

## Takeaways

- **Old products can keep growing through tuning.** A 13 year old game still earns because it is tested and adjusted all the time.
- **Put the rules on the server.** Prices and offers that live in downloadable config can change without shipping a new app.
- **Segment by behavior.** Payers, ad watchers and fans of the other games each get a different version.
- **Log every result against the test.** Each ad's earnings are tied to a test version, so they always know which version won.
- **Run many tests at once.** Over 100 versions at a time means they learn fast.

## Lesson

**Make prices and offers something you can change and test without a release.** Subway Surfers keeps its money rules in server config and measures every version against real earnings. That is how a game stays profitable for over a decade.

**How to apply it:** Keep paywall copy, prices and free limits in a server config, and log every upgrade against the version the user saw so you can tell which one works.
