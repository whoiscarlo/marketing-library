---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 1 min 5 s
tags: [business-terms, ad-monetization, game-design, dynamic-difficulty, rewarded-ads, reverse-engineering]
---

# How Block Blast Rigs the Game to Sell Ads

## Summary

An unnamed creator who decompiles popular apps with AI looks inside Block Blast, a free puzzle game they say makes **over $100 million from ads**, more than Candy Crush.

| Metric | Value |
|---|---|
| Ad revenue claimed | Over $100M |
| Score bonus after a revive | About 10%, hidden |

**The core finding: how well you do depends less on skill and more on what you are worth in ads.**

1. **It scores you.** Phone model, country, how much your past ads earned, even whether you turned off vibration all go into an XGBoost model (a common prediction model) that runs on your phone and predicts your ad value.
2. **It tunes difficulty to that score.** A rule called "boost then kill" quietly makes the game easier, so you feel you are on the best run of your life, until you hit your usual game length.
3. **It waits for an expensive ad.** A rule called "high value ad harvest" checks that you have a history of watching ads, helps you beat your high score, then a "death algorithm" rigs your next turn so you cannot survive.
4. **It sells the revive.** The first thing you see after losing is an offer to revive by watching that ad. If you revive, it secretly adds about 10% to your high score so you come back.
5. **It tests the timing.** It runs experiments on the exact minute to make you lose and measures which one gets the most revive ads watched.

These are the creator's claims from reading the code. They are not checked here.

## Takeaways

- **Every player gets a value score.** The game predicts what each person is worth and treats them differently because of it.
- **Easy streaks set up the ask.** Letting someone feel they are winning makes losing hurt more, which makes the revive offer land.
- **The offer comes at the moment of loss.** The ad is shown exactly when the player most wants to keep going.
- **Small hidden rewards bring people back.** A secret score bump makes the next session feel like progress.
- **Even the timing is tested.** They A/B test which minute to end a run, not just which ad to show.

## Lesson

**Put the ask at the moment the person wants to continue most.** Block Blast builds that moment on purpose: a run that feels great, a sudden loss, then an offer that lets you keep going. The same timing works without rigging anything: ask when the user has just felt a real win or is about to lose something they care about.

**How to apply it:** Show the "save this brand" or upgrade prompt right after a user finds a brand they love, not on a cold screen. Do not copy the rigged parts.
