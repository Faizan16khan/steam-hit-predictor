# M1: Data tour

Dataset: Hugging Face `FronkonGames/steam-games-dataset`, loaded with `datasets`, explored with Polars.
Environment: Python 3.12.16 (uv venv). Script: `M1.py`.
All shares below are out of **N = 124,146** rows unless stated otherwise.

---

## Three-sentence summary

1. The HF copy has **124,146 games**, 16.6% fewer than the README's 148,909. Rows run from Jun 30, 1997 to early Feb 2026 (plus 2 games with announced future dates), but the **review counts were last refreshed around early June 2025**, and many zeros mean "never collected."
2. Reviews are extremely skewed: **33.2%** of games have zero reviews, **55.6%** have 10 or fewer, and only **24.7%** reach 50+.
3. Two columns (`tags`, `movies`) are empty in every row, and about **8.4k rows (~6.8%)** are missing genres, descriptions or developers. I haven't checked yet whether those are the same rows.

---

## Q1. How many rows? Does it match the README?

- Loaded: **124,146** rows.
- README says: **148,909**.
- Gap: 148,909 − 124,146 = **24,763 rows missing (16.6%)**.

Possible reasons (none tested yet):
- The README describes a different version of the data (newer or older snapshot) than the files on HF.
- Rows were lost when the data was converted to the HF format. This is plausible because the same copy also lost every value in `tags` and `movies`, so the conversion was lossy at least once.
- Delisted or removed games were dropped between versions.
- Duplicates were removed.

- [ ] Check the HF Files tab for a raw JSON/CSV and count its rows (20-minute cap). Switch only if it really has more rows.

---

## Q2. Earliest and latest `release_date`?

**`release_date` is stored as text** (e.g. `"Sep 9, 2025"`), so my first min/max sorted it alphabetically and gave Apr 1, 1999 / Sep 9, 2025. Those are just the alphabetically first and last possible dates ("Apr" is the first month alphabetically, "Sep" the last, and "Sep 9" sorts after "Sep 30" because 9 > 3). Parsed into a real date column `release` with `str.to_date("%b %d, %Y")`: **0 rows failed to parse**.

| | Sorted as text (wrong) | Real dates |
|---|---|---|
| Earliest | Apr 1, 1999 | **Jun 30, 1997** |
| Latest | Sep 9, 2025 | **Sep 8, 2026** |

The latest date is misleading, though. Games per month:

| Month | Games | Share with 0 reviews |
|---|---:|---:|
| 2025-06 | 1,999 | 94.9% |
| 2025-07 | 2,264 | 95.6% |
| 2025-08 | 2,188 | 96.3% |
| 2025-09 | 2,111 | 96.4% |
| 2025-10 | 2,564 | 97.6% |
| 2025-11 | 2,410 | 97.3% |
| 2025-12 | 1,909 | 97.2% |
| 2026-01 | 1,565 | 100% |
| 2026-02 | 50 | 100% |
| 2026-03 | 1 | 100% |
| 2026-09 | 1 | 100% |

What it tells me:
- **Rows were collected up to ≈ Feb 2, 2026** (review counts are older: last refreshed ~early June 2025, see "Review counts are stale"). Releases run at ~1,500–2,500 a month, then Feb 2026 has only 50 (about one day's worth at January's pace: 1,565 ÷ 31 ≈ 50 a day). The last rows in the file are dated Feb 1–2, 2026.
- **The Mar 2026 and Sep 2026 games had announced future dates.** They weren't out yet when the data was collected, so they can't have reviews. Drop them (2 rows).
- **Review counts for recent games look stale** (see "Other findings").

Caveat found while checking: `release_date` is the date the Steam store page shows, not always the original release.
- Max Payne: dataset says **Jan 6, 2011**. The game came out in **2001** (Steam release 2008).
- So release dates for old games are unreliable. See proposed cutoff P1 in DECISIONS.md.

---

## Q3. Review counts (`total = positive + negative`)

| Reviews (`total`) | Games | Share |
|---|---:|---:|
| 0 | 41,195 | 33.2% |
| 1–10 | 27,856 | 22.4% |
| 11–49 | 24,474 | 19.7% |
| 50–999 | 23,414 | 18.9% |
| 1,000+ | 7,207 | 5.8% |
| **Total** | **124,146** | **100%** |

The questions as asked:
- 0 reviews: **41,195 (33.2%)**
- 10 or fewer: **69,051 (55.6%)**
- 50 or more: **30,621 (24.7%)**

How it was checked:
- Every bucket was counted with **its own filter**, not by subtraction: 69,051 (≤ 10) + 24,474 (11–49) + 30,621 (≥ 50) = 124,146 ✓.
- Bigger-than check: count(≥ 50) = 30,621 ≥ count(≥ 1,000) = 7,207 ✓.
- Because every row landed in exactly one bucket, **`total` has zero nulls**. In Polars, null + anything = null, so **`positive` and `negative` have no nulls either**.
- ⚠️ **Corrected in M2:** I first concluded their zeros were real zeros. That was wrong. Missing data can be stored as 0 instead of null, and in this dataset a 0 often means "never collected" (see "Review counts are stale" below). Lesson: **no nulls doesn't mean no missing data.**

What it means for M2: a hit needs 50+ reviews, so **at most 24.7% of games can be hits**. That's the ceiling before the 80%-positive rule is applied.

---

## Q4. Which 5 columns have the most missing or empty values?

Raw count of "null, zero, empty string, `[]`, `{}` or empty list" per column (after fixing the `cs.numeric()` bug):

| Rank | Column | Empty or zero | Share | Does zero/empty mean missing? |
|---|---|---:|---:|---|
| 1 | `tags` | 124,146 | 100% | Yes: type is `list[null]`, empty in every row |
| 2 | `movies` | 124,146 | 100% | Yes: empty in every row |
| 3 | `user_score` | 124,106 | 99.97% | Yes: only 40 rows have a value |
| 3 | `score_rank` | 124,106 | 99.97% | Yes: only 40 rows have a value |
| 5 | `required_age` | 122,869 | 99.0% | **No**: 0 means "no age gate", a real value |

If you only count real missing values (drop `required_age`), #5 becomes a tie: `metacritic_score` and `metacritic_url`, both **119,889 (96.6%)**. The exact match is the proof that `metacritic_score = 0` means "no Metacritic review", not a score of zero.

Note: the old answer in `M1.py` (tags, movies, score_rank, metacritic_url, reviews) was written **before** the line-45 fix, when every numeric column wrongly showed 0 empties. It's out of date. Update the comment.

---

## Q5. Three games I know: dataset counts vs Steam store page

- [ ] Not done yet. For each game, record: name, appID, dataset positive / negative, store page positive / negative, difference, and why they differ.

| Game | appID | Dataset + / − | Store page + / − | Difference | Why? |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

---

## Other findings

**Zeros that are real values (not missing):**
- `price = 0` → free game. **26,412 games (21.3%)**.
- `required_age = 0` → no age gate.


**Zeros that mean missing:**
- `positive` / `negative` = 0 → **often "never collected"** (9 of 10 checked had reviews on Steam; see below).
- `metacritic_score = 0` → no Metacritic review (matches the 119,889 empty URLs exactly).
- `user_score = 0` → no score (only 40 rows have one).

**Lost columns and replacements:**
- `tags` and `movies` are empty in every row. `tags` has type `list[null]`, which means no row ever contained a tag. The data was lost before download; it's not a bug in my code (Max Payne, which has tags on Steam, shows `[]`).
- Possible stand-ins for tags, by how many games have a value:

| Column | Games with a value | Share |
|---|---:|---:|
| `short_description` | 115,831 | 93.3% |
| `genres` | 115,727 | 93.2% |
| `categories` | 115,186 | 92.8% |

**Possible "shell" rows:** these columns each have about 8.3k–9.0k empty rows (6.7–7.2%):

| Column | Empty |
|---|---:|
| `categories` | 8,960 |
| `publishers` | 8,833 |
| `developers` | 8,437 |
| `detailed_description` | 8,428 |
| `genres` | 8,419 |
| `short_description` | 8,315 |

- [ ] Check whether these are the same rows. If they are, compare their review buckets with the rest before deciding to drop them (P3 in DECISIONS.md).

**Review counts are stale (found in M2, biggest finding so far):**

Zero-review share by release month, the key rows:

| Period | Zero-review share | What it means |
|---|---|---|
| 2014–2017 | under 2% | Fine |
| 2018–2020 | 4–9% | Mostly fine |
| Apr 2021 | jumps 11.5% → 22.0% in one month | Playtests + stale counts |
| 2021–2024 | 18–31% (without Playtests) | Many stale zeros |
| May 2025 → Jun 2025 | **49.8% → 94.9%** | Review counts frozen from here |

1. **June 2025 cliff.** A +45-point jump in one month can't be natural ageing. Review counts were last refreshed around early June 2025, while rows kept being added until Feb 2026 with roughly the count they had when added (almost always 0). Games released Jun 2025 onward: **17,062 games, no usable label.**
2. **Playtests.** Steam Playtests are separate test apps that **can't receive user reviews**. The feature launched in beta Nov 2020 (zero share 7.1% → 12.4%) and opened to all developers Apr 2021 (11.5% → 22.0%). 8,135 Playtests from 2020–2026. Removing them explains about a third of the 2021 jump (+14.0 points → +9.6 points).
3. **Stale zeros everywhere.** Checked 10 zero-review games on their Steam pages:

| Year | Game | Dataset | Steam |
|---|---|---|---|
| 2022 | iles | 0 | 44 |
| 2022 | Idle Monster TD: Evolved | 0 | 1,254 (Mostly Positive) |
| 2022 | Hook & Go | 0 | 0 |
| 2022 | Vanilla Brain Exam | 0 | 8 |
| 2022 | The Tower | 0 | 12 |
| 2019 | HENTAI EXOTICA vol.2 | 0 | 41 |
| 2019 | Eleanor 3 | 0 | 181 (Mostly Positive) |
| 2019 | Strip Shooter | 0 | 18 |
| 2019 | Chasing the Stars | 0 | 44 |
| 2019 | Pretty – Exotic | 0 | 10 |

   - **9 of 10 zeros were wrong**, including in 2019, inside the "clean" era.
   - **0 of 10 labels would change:** every one is under 50 reviews or under 80% positive. The stale games are small, low-visibility titles.
   - With 0 of 10, the 95% upper limit is about 3/10 = 30% (rule of three). Probably rare, but not measured.
   - Zeros are rare in 2014–Mar 2021 (~5% of rows) and common in 2021–2024 (26%). That's why the label window ends Mar 2021 (D11).
4. **Fix later:** the review-API client (M9) can count reviews for a few hundred zero-review games automatically, measure the real flip rate, and re-label 2021–2024.

**Smaller oddity:** zero share also stepped up in Nov 2020 (7.1% → 12.4%), matching the Playtest beta launch.

**Other:**
- `website`: **50,065 games (40.3%)** have one. Possible launch-day feature, to be judged in M3.
- **Early Access risk:** `release_date` may be the full-release date, not the Early Access start. Baldur's Gate 3, for example, entered Early Access in Oct 2020 and fully released Aug 3, 2023.
  - [ ] Check BG3's `release_date` in the data.

---

## Bugs caught

1. **`cs.numeric == 0`** (missing parentheses) made every numeric column show 0 empties.
   - Fixed to `cs.numeric() == 0`.
   - Verified after the fix: `total` zeros = 41,195 (matches the direct count), and `metacritic_score` zeros = `metacritic_url` empties = 119,889.
2. **The "≥ 50 reviews" filter returned 279; the true count is 30,621** (about 110× too low).
   - Caught by a bigger-than check: ≥ 1,000 alone gave 7,207, and ≥ 50 can't be smaller than that.
   - Cause: _[fill in, one line]_.
3. **Subtraction hides nulls.** Computing 11–49 as "total minus the other buckets" would have quietly stuffed any null rows into that bucket. Counted it with its own filter instead (24,474 ✓).
4. **Dates stored as text sort alphabetically.** `min()`/`max()` on `release_date` gave Apr 1, 1999 / Sep 9, 2025, which are exactly the alphabetical extremes. The real range is Jun 30, 1997 to Sep 8, 2026, with rows collected up to ~Feb 2, 2026.
   - Caught because the results matched the alphabetical pattern too perfectly.
   - Fixed by parsing to a real date (`release`). 0 rows failed to parse.

---

## Open questions (mine to answer)

- [ ] The null summary only covers numeric, string and list columns. Which 3 columns does it skip, and why?
- [ ] Who puts tags on a Steam game, and when? Find one tag on Max Payne's store page that couldn't have existed on launch day. What does that mean for tags as a feature?
- [x] From which release year do the counts look trustworthy? Answered in M2: label window 2014 → Mar 2021 (D10, D11).

---

## Still open

Carried into M3:
- [ ] Shell-row overlap check
- [ ] BG3 release date check
- [ ] Launch-day tags question

Small:
- [ ] Fill in the cause of bug #2
- [ ] Update the stale Q4 comment in `M1.py`
- [ ] Accept or change P1–P3 in DECISIONS.md

Dropped for Weekend 1 (logged as limitations in the README): Q5 three-game comparison, raw-source row count, which 3 columns the null summary skips.
