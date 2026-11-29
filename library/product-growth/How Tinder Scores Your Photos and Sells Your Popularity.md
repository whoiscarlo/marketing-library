---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 1 min 18 s
tags: [business-terms, marketplace, recommendation-algorithm, paywall, upsell, reverse-engineering]
---

# How Tinder Scores Your Photos and Sells Your Popularity

## Summary

An unnamed creator reverse engineered Tinder to learn about its algorithm and how it gets **8.5 million people to pay every month**.

| Metric | Value |
|---|---|
| Paying users claimed | 8.5M a month |
| Photos scanned by Photo Selector | Up to 20,000 from the last 2 years |
| Photos picked | Best 27 |

**The core finding: Tinder calculates two things, what you want and how much you are wanted, and then sells against the second one.**

1. **What you want.** Every photo you swipe right on becomes an embedding (a list of numbers describing the image) and they are averaged into your type. It even times how long you look at each photo.
2. **How much you are wanted.** RSRR, the right swipe received ratio: out of everyone who sees you, how many swipe right.
3. **A model on your phone.** Tinder trained a model that predicts RSRR for any photo. Photo Selector scans up to 20,000 of your photos and picks the best 27. Tinder says it stays on device, but each photo's RSRR score, how explicit it is and how young you look in it are still sent back.
4. **The creator's test.** They pulled the model out and ran it on their own synthetic photos. Their results: mirror selfies tripled the score, more revealing clothes raised it for everyone, darker skin lowered it, sunglasses and outdoor photos helped men but not women, and being heavier or older hurt women's scores but not men's.
5. **Selling your popularity.** If your profile is popular, some people who swipe right on you get sent into a paywall flow. The sale is tagged "high RSRR upsell" so Tinder knows what your popularity earns.

These are the creator's claims and results from a homemade test. They are not checked here.

## Takeaways

- **Measure both sides of a marketplace.** Tinder tracks what each user wants and how much each user is wanted.
- **Implicit signals beat stated ones.** Time spent looking at a photo says more than a preferences form.
- **Your best users are a sales tool.** Popular profiles are used to push other people to pay.
- **Tag every sale with its cause.** Labeling the upsell lets them measure exactly what each lever earns.
- **Models carry bias from their data.** The creator's test suggests the score rewards and punishes looks in unequal ways.

## Lesson

**The most valuable thing in a marketplace is knowing what people want and who they want it from.** Tinder turns both into numbers, then puts its paywall at the moment someone reaches for a person in high demand.

**How to apply it:** Track which brands get saved most and how long users look at each one, and use that to rank results. Be careful that the ranking does not quietly bury small brands for reasons that have nothing to do with fit.
