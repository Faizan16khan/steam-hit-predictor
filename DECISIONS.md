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

---

## Rejected

| Idea | Why not (for v0.1) |
|---|---|
| Definition B: judge only games with 50+ reviews | On launch day you can't know if a game will reach 50 reviews; a B-model would overstate every game's chances (e.g. "50% loved" when the real chance is about 0.247 × 0.50 ≈ 12%). |
| Stricter "commercial hit" thresholds (500–1,000 reviews for indie, 10,000 for major) | Hits become rare, recent games get mislabeled (500 reviews takes much longer to reach than 50), and "indie" is self-labeled by the developer. Re-check later as a sensitivity test. |
| Label window 2014 → end of 2024 (~95k games) | 2.4× more data, but 26% of 2021–2024 rows have a 0 that's usually stale. Revisit after the review API can re-count them. |

---

## Proposed (decide in M3)

| # | Proposal | Why | Evidence / still to check |
|---|---|---|---|
| P2 | Zero means different things by column. **Real value:** `price` 0 = free, `required_age` 0 = no age gate. **Missing:** `metacritic_score` 0, `user_score` 0. | Treating "free" as "missing" would throw away 21.3% of games' real price info. Treating "no Metacritic review" as a score of 0 would invent a terrible score. | `metacritic_score` zeros = empty `metacritic_url` = 119,889 (exact match). Price 0 = 26,412 (21.3%). Most of these columns are post-launch and may be banned in M3 anyway. |
| P3 | Decide on the ~8.4k "shell" rows (no genres, descriptions or developers) **after** checking them, not before. | If they're mostly 0-review games, dropping them shifts the base rate. That's a bias, and it must be logged with a count. | [ ] Are they the same rows? [ ] Their review buckets vs the rest. |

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

---

## Known limitations (go in the README)

- **Stale zeros:** ~5% of rows in the label window have a 0 that may be stale (D5). Measured flip rate 0 of 10; true rate unknown until the review API check.
- **Missing rows:** the HF copy has 24,763 fewer rows than its README (cause unknown).
- **Older market:** training on 2014–Mar 2021 games to predict today's games means drift is expected. That's what monitoring (M9) is for.
- **Replay window:** the guide's "replay as if live in 2025" can't work, because 2025 labels are broken. The replay period moves inside the label window; set it in M4.
- **Hit rate falls:** the hit rate falls from 34.9% (2014) to 18.7% (2020), so expect base-rate drift between training and test years; handled by the time split in M4.

---

## Coming up (fill in at each mission)

- **M3:** leakage table (column → known at launch / after launch / unsure → reason), and the allow-list. Also decide P2 and P3.
- **M4:** split dates and the replay window, and why.
