---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 1 min 14 s
tags: [business-terms, dynamic-difficulty, mobile-games, rewarded-ads, in-app-purchases, personalized-offers, reverse-engineering]
---

# How Candy Crush Decides How Close You Get to Winning

## Summary

An unnamed creator reverse engineered Candy Crush to learn how a 14 year old game still makes **almost a billion dollars a year**. Their answer: the game decides how close you should be to winning on every single move.

| Metric | Value |
|---|---|
| Revenue claimed | Almost $1B a year |
| Age of the game | 14 years |
| Size of the table sent to your phone | 600,000 rows |
| Extra candies it can drop on your last move | Up to 56 |

**The core finding: one number, how close you are to beating the level, runs both the difficulty and the sales pitch.**

1. **Pass proximity.** The game calculates how close you are to beating a level. The code calls it pass proximity.
2. **A target for every move.** A 600,000 row table is downloaded to your phone. It says what your pass proximity should be after each move.
3. **A check after each move.** If you are behind the target, the odds shift in your favor. On your last move it can drop up to 56 extra candies onto the board.
4. **A brake for good players.** If you are playing too well, a branch in the code named Harder shifts the odds against you.
5. **Two ways to keep playing.** Everyone loses in the end, so the game offers an ad or a purchase. Watch an ad and the closer you were to winning, the smaller the reward.
6. **A priced way out.** If you pay, a machine learning model decides how much you get for your money. It looks at your pass proximity, your losing streak, whether you are low on lives and your place in the weekly race.

These are the creator's claims and are not checked here.

## Takeaways

- **Pick one number for progress and steer by it.** Candy Crush measures how close you are to a win and builds everything else on that.
- **Keep people near the edge of success.** Too easy is boring and too hard makes people quit, so the game holds each player close to winning.
- **Adjust for each person, not for the average.** The same level helps a struggling player and slows down a strong one, which is why it works for all kinds of players.
- **Offer help at the moment of the near miss.** The ad and the purchase both show up right after a loss, when the player most wants one more try.
- **Give less when the person needs less.** A player who was nearly there gets a smaller ad reward because a small push is enough.
- **Price from context.** Losing streak, lives left and race position all feed what a purchase gives you.

## Lesson

**The number that tells you how engaged someone is can also tell you when and what to offer them.** Candy Crush uses pass proximity twice: first to keep the level feeling winnable, then to size the reward when you lose. The honest version: measure how close each user is to the result they came for, help the ones who are falling behind, and make your paid offer at the moment they are one step short. Do not secretly make things harder for the people who are doing well.

**How to apply it:** Track how close each user is to their goal (for example brands saved toward a full shortlist), give extra help when a search comes up thin, and show the upgrade prompt when they are one step from finishing, not at random.
