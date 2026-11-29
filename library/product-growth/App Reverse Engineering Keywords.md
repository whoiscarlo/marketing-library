---
format: video
author: App teardown creator (unnamed)
speakers: Unnamed creator who decompiles apps with AI
tags: [business-terms, glossary, reverse-engineering]
---

# App Reverse Engineering Keywords

Terms from the seven reverse engineering videos (Block Blast, Candy Crush, Dicero, Duolingo, Subway Surfers, TikTok and Tinder), in plain words, with a line from the video and a worked example. All the app details are the creator's claims from reading the code, not checked facts.

## Scoring the user

### Predicted user value
A guess, made by the app, of how much money one person will bring in, mostly from ads or purchases. The app then treats people differently based on it.

- **From the video (Block Blast):** "It all goes into an XGBoost model that runs locally on your phone that predicts how much you can be worth to them in ads."
- **Example:** two players open the game. One has watched 40 ads this month on a new iPhone in the US, the other has watched none. The first gets the easy streak and the expensive ad, the second just plays.

### XGBoost
A common type of prediction model. You feed it a list of facts about someone and it gives back a number, such as "likely worth $0.80 in ads today". It is small and fast enough to run on a phone.

- **From the video (Block Blast):** phone model, country, past ad earnings and "even whether you turned off the vibration on your phone" all go into it.
- **Example:** inputs of iPhone 16, US, $12 of past ad revenue, vibration on. Output: high value player.

### On-device model
A prediction model that runs on the phone itself instead of on the company's servers. It is fast and works offline, but the results can still be sent back.

- **From the video (TikTok):** the app runs "over 25 AI models on your phone."
- **From the video (Tinder):** "Tinder claims everything stays on device, but they still collect each photo's RSRR score."
- **Example:** a motion model reads the phone's sensors and decides "lying down" without sending raw sensor data, then sends only that label with the next feed request.

### Embedding
A list of numbers that describes something, like a photo, so a computer can compare it with others. Similar photos get similar numbers.

- **From the video (Tinder):** "Tinder learns your type by turning every photo you swipe right on into an embedding and averaging them."
- **Example:** you swipe right on 30 photos. Their 30 embeddings are averaged into one, and that average is "your type". New profiles closest to it are shown first.

### RSRR: Right Swipe Received Ratio
Out of everyone who sees your profile, the share who swipe right on you. Tinder's measure of how wanted you are.

- **From the video (Tinder):** "out of everyone who sees you, how many actually want you."
- **Example:** 1,000 people see you and 150 swipe right. RSRR = 15%. A high RSRR profile is used to sell to the people who like it ("high RSRR upsell").

### Recommend scores
The odds, worked out for each video before you see it, that you will do a certain thing with it.

- **From the video (TikTok):** how likely you are "to skip it, finish it, like it, open the comments or follow the creator."
- **Example:** a cooking clip scores skip 20%, finish 70%, like 15%. A dance clip scores skip 60%. The cooking clip goes first.

### Pass proximity
How close a player is to beating the current level. Candy Crush uses it to set the difficulty and the size of rewards.

- **From the video (Candy Crush):** a 600,000 row table sent to your phone "says what your pass proximity should be after each move."
- **Example:** the table says you should be 80% done by move 15 and you are at 60%. The odds shift your way, and on the last move up to 56 extra candies can drop.

## Steering the game

### Dynamic difficulty
The game makes itself easier or harder for each player while they play, instead of every level being the same for everyone.

- **From the video (Block Blast):** "depending on your value, it'll make the game easier or harder."
- **From the video (Candy Crush):** if you play too well, a branch in the code called "Harder" shifts the odds against you.
- **Example:** a struggling player gets helpful pieces three turns in a row. A strong player gets awkward ones.

### Boost then kill
A Block Blast rule that makes a run easy until you think it is your best game ever, then ends it around your usual game length.

- **From the video (Block Blast):** "So you think you're on the best run of your life right up until you hit your average game length."
- **Example:** your usual game lasts 6 minutes. The game feeds you easy pieces until about minute 6, then stops helping.

### Death algorithm
A Block Blast rule that rigs your next turn so there is no way to survive, timed for when an expensive ad is ready.

- **From the video (Block Blast):** a rule called "high value ad harvest" helps you beat your high score, "before it triggers something called the death algorithm, which rigs your next turn."
- **Example:** you pass your high score, an expensive ad has loaded, the next three pieces cannot fit anywhere.

### Near miss
Losing when you were very close to winning. It makes people want one more try, which is when the game shows an ad or a purchase.

- **From the video (Candy Crush):** "Watch an ad and the closer you were to winning, the smaller the reward."
- **Example:** you needed 2 more jellies. A 3 move bonus is enough, so that is all the ad gives you.

## Ads and paid growth

### Rewarded ad (revive)
An ad the player chooses to watch in return for something, like an extra life or a second chance.

- **From the video (Block Blast):** "the moment you lose, the first thing you see is an offer to revive if you watch that same ad."
- **Example:** you lose, a "Watch an ad to continue" button appears, you watch 30 seconds and keep your run.

### Ad harvest
Designing the game so that it produces as many valuable ad views as possible, rather than mainly being a fun game.

- **From the video (Block Blast):** "It's more of an ad harvest with a rigged game loop built to squeeze every penny out of you."
- **Example:** loss timing, revive offers and the secret 10% high score bonus all exist to get one more ad watched.

### Purchase signal (conversion event)
A message an app sends to ad platforms like Meta or Google saying "this person just bought". The platforms use these to find more people like them.

- **From the video (Dicero):** "when someone makes a $40 purchase, the code actually sends five purchase signals to its ad trackers for that one sale."
- **Example:** one $40 buyer reported five times looks like five buyers, so the ad platform hunts harder for people like them.

### Optimizing for signals, not dollars
Ad platforms learn from how many conversion events arrive, not from how much money each one was worth, unless you set up value based bidding.

- **From the video (Dicero):** "since ads are optimized by signals instead of dollars, that one big spender counts five times."
- **Example:** honest version: send a "first purchase", a "day 2 return" and a "second purchase" event, each a real and separate action.

### Upsell flow
A paid offer shown at a planned moment, tagged so the company can measure what that moment earns.

- **From the video (Tinder):** "the sale literally tagged as high RSRR upsell, so Tinder can measure exactly what your popularity earns."
- **Example:** someone swipes right on a popular profile and gets a paywall saying "See who likes you with Gold".

### Review gating
Only sending happy users to the public App Store rating. Apple does not allow it, but asking right after a good moment is fine.

- **From the video (Dicero):** "pick anything lower than 5 stars, it just thanks you and keeps the score to itself."
- **Example:** allowed: show Apple's rating prompt right after a player wins a level. Not allowed: a 5 star screen that hides anything lower.

## Testing and live tuning

### Rules engine
Code that checks facts about the player and picks what happens next: prices, ads, power-ups and speeds.

- **From the video (Subway Surfers):** it checks "up to 158 different things, including whether you've ever paid, how much you've spent, how many hours since your last ad."
- **Example:** rule: "never paid AND last ad over 2 hours ago" means show a rewarded ad offer at the shop.

### Remote config
Settings the app downloads from the server, often as JSON files, so the company can change prices or rules without releasing a new version.

- **From the video (Subway Surfers):** "these rules ship as JSON files the game gets from the server, and they can rewrite it for anyone at any time."
- **Example:** change a power-up from 500 to 1,500 coins for one group of players today, with no App Store update.

### A/B test versions
Different versions of the app shown to different groups at the same time, with results logged against each one.

- **From the video (Subway Surfers):** "Right now, there are 112 different versions being tested on players, and every ad you watch gets logged with exactly how much it made them and which test version you were on."
- **From the video (Block Blast):** "they even run experiments on the exact minute to make you lose."
- **Example:** version A prices a power-up at 500 coins, version B at 1,500 with no ad option. Compare ad and purchase revenue per player.

## Keeping people coming back

### Churn prediction
Working out, for each user, the odds they will stop using the app. Duolingo calculates this every day.

- **From the video (Duolingo):** a folder called Churn holds "one number about you every single day, the odds you'll come back tomorrow."
- **Example:** you did 1 lesson today, got many answers wrong and the app crashed. Your return odds drop from 80% to 45%, so you get a reminder tomorrow.

### Notification timing
Sending a message when the person is likely to see it and act, not at a fixed hour for everyone.

- **From the video (Duolingo):** it fingerprints Wi-Fi networks "so they can detect whether you're likely at home before they send certain notifications", and checks "whether your phone was on silent."
- **Example:** you are usually on your home Wi-Fi after 7 pm, so the streak reminder goes out at 7:15 pm, not at 2 pm while you are at work.

### Permission win-back
Asking a user who turned notifications off to turn them back on, with the reason they care about most.

- **From the video (Duolingo):** "they pitch you to turn them back on based on whatever they've calculated you care about the most. So a friend's progress, a spot on the leaderboard, or even your own streak."
- **Example:** "Your 42 day streak ends tonight. Turn on reminders so you don't lose it."

### Exit prediction (rescue batch)
A model that guesses the user is about to leave, so the app can change what it shows before they go.

- **From the video (TikTok):** if the model says you will skip the rest of the loaded videos, "your phone asks for an emergency batch." Keep skipping and "a live video is put into your feed."
- **Example:** you skip 4 videos in a row. The next batch switches from cooking to comedy.

### Prefetch (ready before you arrive)
Loading content in the background before the user opens the app, so there is no wait.

- **From the video (TikTok):** another model "predicts when you will next open the app, so TikTok can start in the background and be ready."
- **Example:** you usually open TikTok at 10 pm. At 9:55 pm it quietly loads your first videos.

## How to apply it

| Keyword | Honest version for your own app |
|---|---|
| Churn prediction | A simple "likely to return" score from actions the app already sees, such as sessions, saves and how the app was opened |
| Pass proximity | Measure how close each user is to the result they came for, and help the ones falling behind |
| Exit prediction | After several skips in a row, switch to a different kind of content instead of more of the same |
| Remote config and A/B tests | Keep paywall copy, prices and free limits on the server, and log every upgrade against the version the user saw |
| Purchase signals | Send real, separate events for the actions that predict value, not just installs |
| Review timing | Ask for a rating right after a good moment, using the store's own prompt |
