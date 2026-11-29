---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 1 min 28 s
tags: [business-terms, recommendation-algorithm, retention, on-device-models, context-signals, churn-prediction, reverse-engineering]
---

# How TikTok Uses 25 On-Device Models to Keep You Scrolling

## Summary

An unnamed creator reverse engineered TikTok to learn what makes its feed so hard to put down. They say the app runs **over 25 AI models on your phone** to work out what will keep you scrolling.

| Metric | Value |
|---|---|
| AI models running on the phone | Over 25 |
| Other variables sent with each request | Over 50 |
| Things scored per video | 5 (skip, finish, like, open comments, follow) |

**The core finding: TikTok does not just learn what you like. It works out what state you are in right now, and it has a rescue plan for the moment it starts losing you.**

1. **Scores before the video plays.** The servers label every video with recommend scores: how likely you are to skip it, finish it, like it, open the comments or follow the creator.
2. **Models that read your state.** One model reads the gyroscope and motion sensors to tell if you are walking, lying down or in a car.
3. **State goes out with every request.** Each request for a new batch of videos carries that state, plus battery level, whether you are charging, screen brightness, whether you are on mute and over 50 other variables. So each batch is picked for the state you are in.
4. **Unsent messages count too.** The creator says a message you type and then decide not to send is still collected.
5. **A model that watches for you leaving.** One model keeps predicting whether you will skip the rest of the loaded videos. If it says yes, your phone asks for an emergency batch.
6. **A last resort.** Keep skipping and you are marked as having lost focus, and a live video is put into your feed.
7. **Sleep and return.** One model guesses whether you have dozed off from how long you have not touched the screen and whether you are lying down. Another predicts when you will next open the app, so TikTok can start in the background and be ready.

These are the creator's claims and are not checked here.

## Takeaways

- **Context beats history.** The same person wants different things on a lunch break and in bed, so TikTok picks for the moment as well as the person.
- **Score several actions, not one.** Skip, finish, like, comment and follow are each predicted on their own, which gives a much fuller picture than a single "will they like it" guess.
- **Predict the exit before it happens.** A model watches for the signs that you are about to leave, so the app can act while you are still there.
- **Have a rescue move ready.** A fresh batch of videos first, then a live video, is a planned escalation for a user who is drifting.
- **Work in small batches.** Sending a few videos at a time lets every batch use the newest information about you.
- **Be ready before the user arrives.** Predicting the next open and loading ahead of it removes the wait at the moment attention is most fragile.
- **Collecting everything has a cost.** Sensor data and unsent messages are the kind of thing that destroys trust and breaks privacy law when users find out.

## Lesson

**Retention comes from reacting to the user's state in real time, not only from knowing their taste.** TikTok's loop is: score every item for several outcomes, read the user's current situation, serve a small batch, watch for signs of leaving, then change course fast. You can copy the loop without the spying. Use signals the user would expect you to have (time of day, device, what they just skipped, how fast they are scrolling) and decide in advance what you will show when someone starts to drift.

**How to apply it:** Rank each batch of brands using what the user did in this session (what they skipped, saved or lingered on), and when someone skips several results in a row, switch to a different kind of result instead of serving more of the same.
