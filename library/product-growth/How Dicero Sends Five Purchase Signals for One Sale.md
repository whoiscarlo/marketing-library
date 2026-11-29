---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 0 min 48 s
tags: [business-terms, ad-signals, paid-acquisition, app-store-reviews, mobile-games, reverse-engineering]
---

# How Dicero Sends Five Purchase Signals for One Sale

## Summary

An unnamed creator used AI to reverse engineer a mobile game (the file is named Dicero; the video does not say the name) that they say makes **over $100,000 a day**. The app plays the ad platforms in a way the creator says no other developer talks about.

| Metric | Value |
|---|---|
| Revenue claimed | Over $100K a day |
| Signals sent per $40 purchase | 5 |
| Distinct ads running | About 9,000 |

**The core finding: ad platforms optimize for purchase signals, not dollars, so the app sends more signals for its best buyers.**

1. **Five signals for one sale.** A $40 purchase fires five purchase events to the ad trackers. One big spender counts five times, so the ad platform hunts for more people like them.
2. **Extra signals for good buyers.** It also sends separate events for people who pay within a day of signing up, come back on day two as paying users, or make a second purchase.
3. **Lots of creative.** Pair those signals with about 9,000 different ads and the platform has plenty to match to the right people.
4. **Filtered review prompt.** It shows its own rating screen with 5 stars already picked. Only a 5 star submit opens the real App Store prompt. Anything lower gets a thank you and stays private. Apple does not allow this.
5. **Good timing.** It only asks for a rating right after a win, which is the part worth copying.

These are the creator's claims and are not checked here.

## Takeaways

- **The ad platform only learns what you tell it.** If you send it signals about your best customers, it finds more of them.
- **Weight your best buyers.** Sending more events for a high value purchase teaches the platform what a good customer looks like.
- **Track the moments that predict value.** Paying on day one, coming back on day two and buying twice are stronger signals than a sign-up.
- **More ads give the platform more to match.** Thousands of creatives let it pair each audience with the ad that works for them.
- **Ask for reviews after a win.** The timing is fair to copy. Filtering out bad ratings is against Apple's rules.

## Lesson

**Ads optimize for whatever event you send, so send the events that mean money.** One $40 sale counted five times tells the platform that buyer is worth five normal ones. The honest version: send real, separate events for the actions that predict long term value (first purchase, return visit, second purchase) and use value based bidding where the platform supports it.

**How to apply it:** Send ad platforms events for the actions that mean a real customer (a save, a return visit in the first week), not just installs or clicks, and ask for a review right after a good experience.
