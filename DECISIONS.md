# DECISIONS.md

Every decision gets one line of why. This file is the interview script.
Status: **Decided** = in effect. **Proposed** = on the table; accept, change or reject it, then flip the status.

---

## Decided

| # | Mission | Decision | Why |
|---|---|---|---|
| D1 | Setup | Python **3.12** in a `uv` venv (not 3.14, not global Python). | TensorFlow supports 3.10–3.13, not 3.14. The Docker base will be `python:3.12-slim`, so local and deployed versions match. Installing into global Python caused a dependency conflict, so everything goes in the venv. |
| D2 | Setup | **Polars** for all data work. | It's on the job list and it's fast. pandas only if a library forces it. |
| D3 | M1 | Use the HF copy of `FronkonGames/steam-games-dataset` as loaded (**124,146 rows**). | Its gaps are measured and logged (rows, `tags`, `movies`, stale review counts). Switch to the original source only if it has meaningfully more rows. |
| D4 | M1 | Review count = **`total = positive + negative`**. | One number for "how noticed is this game". It's the count as of the data snapshot (rows collected up to ~Feb 2, 2026; review counts last refreshed ~early June 2025), and stale for many games (see D5). Used **only to build the label**, never as a model input. |
| D5 | M1 → corrected in M2 | A **0** in `positive` / `negative` often means **"never collected"**, not "no reviews". Zero-review games stay labeled **"not a hit"**. | Originally assumed zeros were real because there are no nulls. Wrong: missing data can be stored as 0. Checked 10 zero-review games on Steam (5 from 2019, 5 from 2022): **9 of 10 had reviews** (8 to 1,254), but **0 of 10 would change label** (all under 50 reviews or under 80% positive). With 0 of 10, the 95% upper limit is ~3/10 = **30%**, so the true flip rate is unknown but probably small. To be measured properly with the review API (M9). |
| D6 | M1 | Drop **`tags`** and **`movies`**. | Empty in all 124,146 rows (`tags` has type `list[null]`). Stand-ins to consider in M3: `genres` (93.2% filled), `categories` (92.8%), `short_description` (93.3%). |
| D7 | M2 | Parse `release_date` (text, e.g. "Sep 9, 2025") into a real date column **`release`**. | As text, min/max sorted alphabetically and gave Apr 1, 1999 / Sep 9, 2025, which are just the alphabetical extremes. Real range: Jun 30, 1997 to Sep 8, 2026. **0 rows failed to parse.** |
| D8 | M2 | Drop **Playtests** (name contains "playtest", any case). **−8,135 rows.** | Steam Playtests are separate test apps that **cannot receive user reviews**, so their 0 is guaranteed and they aren't games. The feature launched in beta Nov 2020 and opened to all developers Apr 2021, matching the two jumps in zero-review share. They explain about a third of the 2021 jump. |
| D9 | M2 | **Hit = 50+ reviews AND 80%+ positive (Definition A).** Source: Steam's own "Very Positive" bar (80%+ across 50+ reviews; community-documented, not official). Label function: `app/labels.py`, 14 boundary tests in `tests/test_labels.py`. | 50 reviews = the game got **noticed**; 80% = players **loved** it. Under 50 reviews, even 100% positive isn't a hit (not noticed). 50+ but under 80% isn't a hit (noticed, not loved). **Why A over B:** when a game launches there are no reviews yet, and nobody knows if it will reach 50, so the model must also learn from the games that got ignored. **Reviews only build the label** (the answer key); the model never sees reviews or review counts, because they don't exist on launch day and using them would be leakage. **Cost:** hidden gems (e.g. 30 reviews at 95%) count as misses, and hits are rare (~20%), so accuracy is useless; judge the model by precision and recall. |
| D10 | M2 | Label window **starts 2014-01-01** (was P1). | Steam user reviews launched Nov 25, 2013. Pre-2014 years have only 1–467 games each, with hit rates of 44–100% (mostly famous survivors that got ported). Old release dates are also unreliable (Max Payne: 2001 game, dataset says 2011). |
| D11 | M2 | Label window **ends 2021-03-31** (was P4). | From Apr 2021, zero-review rows jump: 2021–2024 is **26%** zero-review (13,843 of 53,170 non-Playtest games) vs **~5%** in 2014–Mar 2021, and most of those zeros are stale (D5). From June 2025, review counts are frozen completely (94.9% zeros in Jun 2025 vs 49.8% in May 2025). This cutoff also removes the 2 games with announced future dates. Window A keeps ~39,900 games. |
| D12 | M3 | For every **allowed feature**, a 0 or empty value is a **real value**, not missing (was P2). | `required_age` 0 = no age gate; empty `website` / `support_url` / `support_email` = the game doesn't have one; empty `screenshots` = none uploaded; empty `notes` = no content warnings. All are launch-day facts. The columns where 0 means missing (`metacritic_score`, `user_score`) and where 0 means free (`price`) are all **Banned** (M3), so their zero problems no longer matter. |
| D13 | M3 | Drop games with **any** of `genres`, `developers` or `short_description` empty (was P3). **−150 rows** (0.38% of 39,876). | Inside the label window, the "shell" problem is tiny: empty genres 74, empty developers 87, empty descriptions 35; all three empty at once 19; any empty 150. In the full dataset these were ~8,400 each, close to the 8,135 Playtests already dropped (D8), so Playtests were likely most of the shells. Many of the 150 aren't games (drivers, dedicated servers, tools). Their hit rate is **8%** (12 of 150, ±4.3 points, so ~4% to 12%), below the 20.8% overall. A real game always launches with a genre, developer and description, so keeping them would teach "blank page → flop", a pattern that never appears on launch day. Effect on the base rate: 8,300 / 39,876 = 20.81% → 8,288 / 39,726 = 20.86%. |
| D14 | M4 | **Split by release date, never randomly.** Train = **2014–2018**, validation = **2019**, test = **2020 – Mar 2021**. Exact sizes (from `M4.py`, after the 150 shell games were dropped): train **21,457** games (54.0% of the 39,726), 4,888 hits, hit rate **22.8%**; validation **7,220** games (18.2%), 1,374 hits, hit rate **19.0%**; test **11,049** games (27.8%), 2,026 hits, hit rate **18.3%**. Total 8,288 hits ÷ 39,726 games = 20.86%, matching D13. Code: `split_by_date` in `app/split.py`, checked by 5 tests in `tests/test_split.py` (date order, no game lost, exact cut dates). Break-test: moving the train/validation cut to Jul 1, 2019 makes the cut-date test fail while the other 4 still pass. The test set is used **once**, at the end of M7. | In real use the model is trained on the past and predicts the future, so evaluation must copy that. A random split would put 2020 games in training and 2016 games in testing, and it would hide the drift in the hit rate (34.9% in 2014 → 18.7% in 2020). Test = the most recent 27.8% of games. Checked that 2019 is a normal year to validate on: its hit rate (19.0%) sits between 2018 (17.4%) and 2020 (18.7%), and with 7,220 games the 95% interval is about ±0.9 points (1.96 × √(0.19 × 0.81 ÷ 7,220)). Considered a longer validation window (train to Jun 2018, validate Jul 2018 – Dec 2019); not needed since 2019 checks out. Mixing 2018 games into validation was rejected because it overlaps train and validation in time. |
| D15 | M5 | **Genre columns: one yes/no column per genre with at least 100 training games.** That gives 17 genres (Indie 15,536 games down to Video Production 105), stored as a fixed list `GENRES_TO_KEEP` in `app/features.py`. The 9 rarer genres (Nudity 93 games down to Movie 1) get no column. Free To Play and Early Access stay banned (leakage audit). Counts come from the 21,457 training games only. | A genre with few games gives a noisy signal. At a 20% hit rate the 95% interval is about ±0.6 points with 15,536 games (Indie), ±7.8 with 100, and ±21 with 14 (Accounting). Genres are multi-label (a game can be Action and Indie), so unlike ANOVA dummies no reference level is dropped. The cutoff uses training counts only, so the test years don't shape the model. The list is fixed rather than recomputed because a saved model expects exactly the columns it was trained on. Rejected: keeping all 26 (some columns would rest on 1–14 games) and one lumped "rare genre" column (it mixes software like Accounting with adult content). The data check also caught a spelling bug: the drop list said 'Free to Play', the data says 'Free To Play' (fixed). |
| D16 | M5 | **Category columns: an allow-list of 17 launch-day categories** (player modes, controller support, VR), each with at least 100 training games, stored as `CATEGORIES_TO_KEEP` in `app/features.py`: Single-player, Multi-player, PvP, Online PvP, Co-op, Online Co-op, Shared/Split Screen, Shared/Split Screen PvP, Shared/Split Screen Co-op, Cross-Platform Multiplayer, MMO, Full controller support, Partial Controller Support, Tracked Controller Support, VR Only, VR Supported, VR Support. Banned on top of the M3 drop list: 8 accessibility tags (Playable without Timed Input, Custom Volume Controls, Stereo Sound, Save Anytime, Camera Comfort, Adjustable Difficulty, Mouse Only Option, Keyboard Only Option) and Remote Play on TV / Tablet / Phone. Left out for now: 8 Steamworks extras (Steam Achievements, Steam Cloud, Steam Leaderboards, Stats, Includes level editor, Captions available, Commentary available, In-App Purchases). | The 21,457 training games use 56 categories; 40 have 100+ games (same cutoff as D15), and 4 of those are on the M3 drop list. A category Steam created after a game's release can only be there if the game was updated later or Valve tagged it, which is a post-launch signal (M3 rule). Accessibility tags reached store pages in June 2025, so a 2014–2018 game with them was revisited years after launch. The Remote Play phone/tablet/TV categories came with Valve's Sept 2019 Remote Play expansion, which set defaults for popular games. The 8 Steamworks extras usually ship at launch but are often patched in later, and the dataset can't tell which; when unsure, leave it out (allow-list). Spelling check: all 5 M3 drop names match the data exactly. Watch the data's own capitalization: 'Full controller support' vs 'Partial Controller Support'. |
| D17 | M5 | **Four simple yes/no columns:** has a website, a support URL, a support email, content notes ("has a value" = not null and not "", D12). **Dropped as near-constant:** `header_image` (99.92% of the 21,457 training games have one; about 17 don't) and `windows` (99.93% run on Windows; about 14 don't). | Training shares: website 65.4% (~14,035 games), support URL 60.9% (~13,067), support email 86.6% (~18,581), notes 5.6% (~1,208). A column that is the same for nearly every game can't separate hits from flops. Leakage check on `notes` (content warnings), share by release year: 2014 4.2%, 2015 4.3%, 2016 3.9%, 2017 4.0%, 2018 8.6%. If old games had their notes filled in after some later Steam change, every old year would rise alike; instead 2014–2017 are flat and only the newest year jumps, which fits Valve opening Steam to more adult content in mid-2018. Kept, with drift noted: later years have more games with notes. |
| D18 | M5 | **`required_age` → one yes/no column, "has an age gate"** (`required_age > 0`). **`screenshots` left out of the baseline** and tested as an M6 experiment. | Age: 21,054 of 21,457 training games (98.1%) have 0 (no gate); the other 403 are spread over 17 (256), 13 (70), 18 (33), 10 (13) and odd values like 1, 3, 6, 7 with 1–3 games each. As a raw number the model would read meaning into age 7 vs 13 from a handful of games; yes/no keeps the signal (403 games, above the 100-game bar) and drops the noise. Screenshots per game: median 8 (25% 6, 75% 11, max 163). Median by release year: 2014 9, 2015 9, 2016 8, 2017 7, 2018 7. Older games having ~2 more fits screenshots being added after launch (the data is a 2025 snapshot) but also fits changing habits (cheaper publishing from mid-2017 brought more low-budget games); the data can't separate the two. Same rule as D16: when unsure, leave it out, then test it. |
| D19 | M5 | **The last three allowed columns:** `name` out of v0.1; `developers` out of v0.1 (a time-aware track record goes to M6); `release` used only for the split (month and year are already M6 experiments). **This closes the allow-list: the baseline uses 39 features** (17 genre + 17 category + 5 simple yes/no columns). | `name` would only feed text features: simple stats (title length, has a number) are weak, and embeddings are a project of their own. `developers`: the 21,457 training games have 15,285 distinct developers, and 11,982 of them (78.4%) have exactly one game, so for most studios the model sees a single game and learns nothing about the studio. The useful form is a track record (share of a studio's earlier games that were hits), but it may only use games released before each game (later games don't exist on launch day), and even a repeat studio has no history on its first game. `release`: the raw date would teach the year → hit-rate trend (34.9% in 2014 down to 17.4% in 2018), which the model can't extrapolate past the years it has seen. |

---

## Rejected

| Idea | Why not (for v0.1) |
|---|---|
| Definition B: judge only games with 50+ reviews | On launch day you can't know if a game will reach 50 reviews; a B-model would overstate every game's chances (e.g. "50% loved" when the real chance is about 0.247 × 0.50 ≈ 12%). |
| Stricter "commercial hit" thresholds (500–1,000 reviews for indie, 10,000 for major) | Hits become rare, recent games get mislabeled (500 reviews takes much longer to reach than 50), and "indie" is self-labeled by the developer. Re-check later as a sensitivity test. |
| Label window 2014 → end of 2024 (~95k games) | 2.4× more data, but 26% of 2021–2024 rows have a 0 that's usually stale. Revisit after the review API can re-count them. |

---

## Data funnel

Each row is one filter, with the count after it. The counts must only go down, and every drop needs a reason.

| Step | Rows | Change | Reason |
|---|---:|---:|---|
| README claims | 148,909 | | |
| Loaded from HF | 124,146 | −24,763 (−16.6%) | Unknown; see notes Q1 |
| Drop Playtests (D8) | 116,011 | -8,135 | Test apps that can't receive reviews |
| Drop pre-2014 (D10) | 114,041 | -1,970 | Before Steam reviews existed; survivor-inflated |
| Drop Apr 2021 onward (D11) | 39,876 | −74,165 | Stale / frozen review counts; 2 unreleased games |
| Drop shell rows (D13) | 39,726 | −150 | Empty genres, developers or description; mostly not real games |

---

## Leakage audit (M3)

The test for every column, in two parts: **(1)** would I know this value on launch day, and **(2)** is the value in this dataset the launch-day value, or was it collected later (rows up to ~Feb 2026, review counts ~June 2025)? A column must pass **both** to be allowed. When in doubt, ban it.

**Categories:** **Launch** = known on launch day, and the dataset value is the launch value → allowed. **After** = only exists after launch → banned. **Unsure** = known at launch in principle, but the value may have changed since → decide case by case.

| # | Column | Category | Reason | Decision |
|---|---|---|---|---|
| 1 | `appID` | Unsure | It is a game ID, increases over time, so it behaves as a hidden clock | Banned |
| 2 | `name` | Launch | Known at launch day | Allowed |
| 3 | `release_date` | Unsure | raw text, replaced by release. | Banned |
| 4 | `estimated_owners` | After | Known after launch | Banned |
| 5 | `peak_ccu` | After | Known after launch | Banned |
| 6 | `required_age` | Launch | Known before Launch | Allowed |
| 7 | `price` | Unsure | Known before but can change after Launch | Banned |
| 8 | `dlc_count` | After | Known after Launch | Banned |
| 9 | `detailed_description` | Unsure | Known before Launch but can be modified afterwards | Banned |
| 10 | `short_description` | Unsure | Known before Launch but can be modified afterwards | Banned |
| 11 | `supported_languages` | Unsure | Games doing well have capital to invest in translation, keeping this column carries the risk of telling the model which game did well | Banned |
| 12 | `full_audio_languages` | Unsure | Games doing well have capital to invest in translation, keeping this column carries the risk of telling the model which game did well | Banned |
| 13 | `reviews` | After | Known after Launch | Banned |
| 14 | `header_image` | Launch | Known before Launch | Allowed |
| 15 | `website` | Launch | Known before Launch | Allowed |
| 16 | `support_url` | Launch | Known before launch for people to use if they need support | Allowed |
| 17 | `support_email` | Launch | Known before launch for people to use if they need support | Allowed |
| 18 | `windows` | Launch | Almost always True; likely dropped in M6 | Allowed |
| 19 | `mac`  | Unsure | Many games are released for mac later once it performs well on PC | Banned |
| 20 | `linux` |  Unsure | Many games are released for linux later once it performs well on PC | Banned |
| 21 | `metacritic_score` | Unsure | Can be known before and after Launch | Banned |
| 22 | `metacritic_url` | Unsure | Can be known before and after Launch | Banned |
| 23 | `user_score` | After | Known after Launch | Banned |
| 24 | `positive` | After | Known after Launch | Banned |
| 25 | `negative` | After | Known after Launch | Banned |
| 26 | `score_rank` | After | Known after Launch | Banned |
| 27 | `achievements` | Unsure | Some can be known pre-launch but some can be known after Launch | Banned |
| 28 | `recommendations` | After | Known after Launch | Banned |
| 29 | `notes` | Launch | Known before Launch | Allowed |
| 30 | `average_playtime_forever` | After | Known after Launch | Banned |
| 31 | `average_playtime_2weeks` | After | Known after Launch | Banned |
| 32 | `median_playtime_forever` | After | Known after Launch | Banned |
| 33 | `median_playtime_2weeks` | After | Known after Launch | Banned |
| 34 | `developers` | Launch | Known before Launch | Allowed |
| 35 | `publishers` | Unsure | Known before Launch but a game can change publisher | Banned |
| 36 | `categories` | Unsure | Known before Launch but can have information post-game-release. Transform: keep player-mode, controller and VR categories; drop Trading Cards, Workshop, Remote Play Together, Family Sharing, Timeline. | Transform |
| 37 | `genres` | Unsure | Mostly set at launch, but two values are statuses that change later. Transform: drop "Free to Play" (games often switch to free after sales drop) and "Early Access" (only games still unfinished at collection time have it) from the list. | Transform |
| 38 | `tags` | After | Known after Launch, can be added by users | Banned |
| 39 | `screenshots` | Launch | Known before Launch | Allowed |
| 40 | `movies` | Unsure | No movies in the dataset | Banned |
| 41 | `packages` | Unsure | Known before Launch but some of the packages have price listed in them as well or the changes in price | Banned |
| 42 | `total` (added) | After | Known after Launch by summing the negative and positive reviews | Banned |
| 43 | `release` (added) | Unsure | Early Access graduates show their 1.0 date, not the day they went on sale; known limitation. | Allowed |
| 44 | `label` (added) | Target | This is what we are trying to predict | Target (never a feature) |


### Tricky columns (M3 checkpoint)

Four columns that look safe at first but fail Part 2 of the test (the dataset value isn't the launch-day value). Each is written as: why it looks safe → why it fails → example → decision.

1. **`price`.** *Looks safe:* the developer sets the price before launch. *Fails Part 2:* the dataset shows the price at collection time, not at launch. *Example:* a game launches at $19.99, flops, and is cut to $4.99, which is what the dataset shows, while a hit from the same year stays at $19.99. The model would learn "cheap → flop" from discounts that happened *after* launch; on launch day both cost $19.99. *Decision:* **Banned.**

2. **`release_date` / `release`.** *Looks safe:* a release date is known on launch day. *Fails Part 2:* for Early Access games, the listed date is the 1.0 date, not the day the game went on sale. *Example:* Slay the Spire went on sale in Early Access in Nov 2017 and reached 1.0 in Jan 2019, so on its listed "launch day" it already had ~14 months of players and reviews. *Bias:* Early Access games that succeed get finished; many flops stay unfinished or are abandoned, so graduated games are more likely to be hits. *Decision:* **Allowed** (needed for the time split in M4), logged as a known limitation; fix later with the review API's Early Access flag on each review.

3. **`categories`.** *Looks safe:* most categories (single-player, co-op, controller support, VR) are built into the game at launch. *Fails Part 2:* some are granted or added after launch. *Example:* **Steam Trading Cards** are only allowed once a game shows enough sales and engagement, so they appear mostly on games that are already doing well. *Reusable rule:* if a Steam feature was introduced after a game's release date (Remote Play Together, Family Sharing, Timeline), the game must have been updated later to get it, which is a post-launch signal. *Decision:* **Transform:** keep player-mode, controller and VR categories; drop Trading Cards, Workshop, Remote Play Together, Family Sharing and Timeline.

4. **`supported_languages` / `full_audio_languages`.** *Looks safe:* languages are chosen by the developer and can be listed at launch. *Fails Part 2:* the dataset shows the language list at collection time, and translations cost money, so games that sell well add languages later. *Example:* a hit might launch in English only and support 12 languages by the snapshot, while a flop stays at 1. The model would learn "many languages → hit" from translations that happened *after* success. *Decision:* **Banned.**

---

## Known limitations (go in the README)

- **Stale zeros:** ~5% of rows in the label window have a 0 that may be stale (D5). Measured flip rate 0 of 10; true rate unknown until the review API check.
- **Missing rows:** the HF copy has 24,763 fewer rows than its README (cause unknown).
- **Older market:** training on 2014–Mar 2021 games to predict today's games means drift is expected. That's what monitoring (M9) is for.
- **Replay window:** the guide's "replay as if live in 2025" can't work, because 2025 labels are broken. The replay period moves inside the label window; set it when M9 is built (v0.2).
- **Early Access graduates:** their listed release date is the 1.0 date, not the day they went on sale, so their "launch-day" features and label include months or years of earlier sales and reviews; graduates are also more likely to be hits. Not detectable cheaply in this dataset; to be flagged with the review API.
- **Categories are a 2025 snapshot:** any kept category could have been added after launch. Only categories Steam created after 2018 (plus the M3 drop list) are banned on evidence; the rest are kept on the assumption they shipped at launch (D16).
- **Hit rate falls:** the hit rate falls from 34.9% (2014) to 18.7% (2020), so expect base-rate drift between training and test years; handled by the time split in M4.

---

## Coming up (fill in at each mission)

- **M3:** ✅ leakage table, allow-list (`app/features.py` + tests), P2 → D12, P3 → D13.
- **v0.1 scope (decided Dec 9):** M4 to M7 plus a README with real numbers. Deployment (M8), monitoring replay (M9) and CI (M10) move to v0.2.
- **M4:** ✅ split dates and exact sizes (D14), `split_by_date` in `app/split.py` + 5 tests (22 tests passing in total), `M4.py` prints split sizes and hit rates, test-set-once rule in CLAUDE.md.
- **M5 (in progress):** ✅ genre, category and simple columns (D15–D18) with functions and tests in `app/prepare.py` (34 tests passing); ✅ allow-list closed (D19, 39 features). Next: baselines and metric functions.
- **M6 experiment ideas:**
  - Train with vs without the release year, compared on the 2019 validation set. The model can only learn the year → hit-rate link for years it has seen (2014–2018); it can't know whether the decline continues, flattens or reverses after that (it flattened: 17.4% in 2018, 19.0% in 2019, 18.7% in 2020).
  - Add "number of games launched the same month" as a competition feature. It's known on launch day and measures the likely cause of the drift (more games, roughly the same players), instead of the calendar.
  - Turn `release` into safe parts (e.g. month) rather than feeding the raw date.
  - Add the 8 Steamworks extra categories back (D16: Steam Achievements, Cloud, Leaderboards, Stats, level editor, Captions, Commentary, In-App Purchases) and compare on 2019 validation. A big jump is a leakage red flag; a modest one supports keeping them.
  - Add screenshot count back (D18) and compare on 2019 validation. Like the D16 extras, a big jump is a leakage red flag, though a real effort signal would also help, so judge the size of the gain, not just its sign.
  - Add a developer track record (D19): for each game, the number of the same studio's earlier games and the share of them that were hits, blank when there are none. Use only games released before the game's own date. Compare on 2019 validation.
