# DECISIONS.md

Every decision gets one line of why. This file is the interview script.
Status: **Decided** = in effect. **Proposed** = my recommendation is on the table; accept it, change it, or reject it, then flip the status.

---

## Decided

| # | Mission | Decision | Why |
|---|---|---|---|
| D1 | Setup | Python **3.12** in a `uv` venv (not 3.14, not global Python). | TensorFlow supports 3.10–3.13, not 3.14. The Docker base will be `python:3.12-slim`, so local and deployed versions match. Installing into global Python caused a dependency conflict, so everything goes in the venv. |
| D2 | Setup | **Polars** for all data work. | It's on the job list and it's fast. pandas only if a library forces it. |
| D3 | M1 | Use the HF copy of `FronkonGames/steam-games-dataset` as loaded (**124,146 rows**). | Its gaps are measured and logged (rows, `tags`, `movies`). Switch to the original source only if it has meaningfully more rows. Missing tags alone isn't enough reason. |
| D4 | M1 | Review count = **`total = positive + negative`**. | One number for "how noticed is this game". It's a lifetime count as of ~Sep 2025, so it's used **only to build the label**, never as a model input. |
| D5 | M1 | Zeros in `positive` / `negative` are **real zeros**, not missing. | `total` has no nulls (independent buckets sum to 124,146), and null + anything = null, so neither column has nulls. |
| D6 | M1 | Drop **`tags`** and **`movies`**. | Empty in all 124,146 rows (`tags` has type `list[null]`). Stand-ins to consider in M3: `genres` (93.2% filled), `categories` (92.8%), `short_description` (93.3%). |

---

## Proposed (decide before M2)

| # | Proposal | Why | Evidence / still to check |
|---|---|---|---|
| P1 | Keep only games with `release_date` **≥ 2014-01-01**. | Steam user reviews launched Nov 25, 2013. Games released before that collected reviews under different rules, so their counts aren't comparable. Old release dates are also unreliable (Max Payne: 2001 game, dataset says 2011). | [ ] Run the filter and log the row count in the funnel below. |
| P2 | Zero means different things by column. **Real value:** `price` 0 = free, `required_age` 0 = no age gate. **Missing:** `metacritic_score` 0, `user_score` 0. | Treating "free" as "missing" would throw away 21.3% of games' real price info. Treating "no Metacritic review" as a score of 0 would invent a terrible score. | `metacritic_score` zeros = empty `metacritic_url` = 119,889 (exact match). Price 0 = 26,412 (21.3%). Most of these columns are post-launch and may be banned in M3 anyway. |
| P3 | Decide on the ~8.4k "shell" rows (no genres, descriptions or developers) **after** checking them, not before. | If they're mostly 0-review games, dropping them shifts the base rate. That's a bias, and it must be logged with a count. | [ ] Are they the same rows? [ ] Their review buckets vs the rest. |

---

## Data funnel

Each row is one filter, with the count after it. The counts must only go down, and every drop needs a reason.

| Step | Rows | Change | Reason |
|---|---:|---:|---|
| README claims | 148,909 | | |
| Loaded from HF | 124,146 | −24,763 (−16.6%) | Unknown; see notes Q1 |
| Release date ≥ 2014-01-01 (P1) | _TBD_ | | |
| Shell rows (P3) | _TBD_ | | |
| Label-maturity filter (M2) | _TBD_ | | |

---

1. A: "50 reviews" is part of what a hit is (noticed). This game is labeled not a hit. Loved, but not noticed enough.
B: "50 reviews" is a trust filter. This game is not judged at all: it's removed, and the model never sees it.

I choose A because when a game gets released, we do not have the reviews yet, so therefore in order for the model to be able to predict on launch day if the game will be a hit or not it is trained on information that we have about the game on launch day and the fact that it was a hit or not. It does not see reviews and review counts because they are not available on launch day so are not accurate predictors of a game being hit on launch day. And the hit predictor, I make it by using the two rules about the number of reviews and the positive percentage of those reviews, the model never sees the stuff that was used in making that column.

Considered stricter commercial-hit thresholds (500–1,000 reviews for indie, 10,000 for major); rejected for v0.1 because hits become rare, recent games get mislabeled, and 'indie' is self-labeled.

## Coming up (fill in at each mission)

- **M2:** hit definition (A or B), thresholds, and why.
- **M3:** leakage table (column → known at launch / after launch / unsure → reason), and the allow-list.
- **M4:** split dates, and why.
