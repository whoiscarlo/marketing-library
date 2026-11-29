---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
length: 0 min 52 s
tags: [business-terms, retention, churn-prediction, push-notifications, engagement, reverse-engineering]
---

# How Duolingo Predicts Whether You'll Come Back Tomorrow

## Summary

An unnamed creator reverse engineered Duolingo to see how it gets **50 million people** to use the app. The answer starts with a folder in the code called **Churn**.

**The core finding: Duolingo calculates one number about you every day, the odds you will come back tomorrow, and then times its messages around it.**

1. **What goes into the number.** Whether you opened the app from a notification, a widget or the icon, how many lessons you did today, how many answers you got wrong, and whether the app crashed since your last visit.
2. **Reaching you at the right moment.** It fingerprints the Wi-Fi networks you join and counts how many days you have been on each one, so it can guess when you are at home before sending some notifications.
3. **Checking if you heard it.** It tracks whether your phone was on silent when a notification arrived.
4. **Winning back notifications.** If you turn notifications off, it pitches you to turn them back on using whatever it thinks you care about most: a friend's progress, a leaderboard spot, or your own streak.

These are the creator's claims and are not checked here.

## Takeaways

- **Predict churn every day.** A daily "will they come back" score turns retention into something you can act on.
- **Use cheap signals.** How the app was opened, lessons done, wrong answers and crashes are all things the app already knows.
- **Timing beats volume.** One message sent when the person is at home and free beats five sent at random.
- **Know if the message landed.** Tracking silent mode tells them whether a notification had any chance of working.
- **Pitch with the person's own motivation.** Friends, rank or streak: the ask to turn notifications back on uses what that user cares about.

## Lesson

**Retention is a number you can predict and move, one person at a time.** Duolingo does not treat everyone the same. It scores each user daily, then picks the moment and the reason most likely to bring that person back.

**How to apply it:** Track a simple "likely to return" score from what you already know about each user, and send reminders tied to their own saved items at the times they usually show up.
