from datasets import load_dataset
import polars as pl
import polars.selectors as cs
import numpy as np
from datetime import date
from app.labels import is_hit

dataset = load_dataset('FronkonGames/steam-games-dataset')

dataset = dataset['train'].to_polars()

#print(dataset.columns)

## a. The number of rows is 124146. The reason for this mismatch could be outdated and old documentation. They could also show raw data the author recorded before some cleaning or preprocessing probably. It could be lower because of deduplication as well or removal of null values.

date_summary = dataset.select(
    pl.col('release_date').min().alias('oldest_date'),
    pl.col('release_date').max().alias('latest_date')
)

#print(date_summary)

## b. The earliest release_date is Apr 1, 1999 and the latest is Sep 9, 2025. Judging from the latest date, it seems like the data was collected or at least modified as recently as September 2025.

df = dataset.with_columns(
    total = pl.col('positive') + pl.col('negative')
)

ct_eq_0 = len(df.filter(
    (pl.col("total") == 0) 
))

ct_under_10 = len(df.filter(
    (pl.col("total") <= 10)
))

ct_over_50 = len(df.filter(
    (pl.col('total') >= 50)
))

ct_btw_11_49 = len(df.filter(
    (pl.col('total') > 10) & (pl.col('total') < 50)
))


#print(f"The number of games with ranks higher than 10 and lower than 50 are: {ct_btw_11_49}")

## c. 41195 games have 0 reviews, games with review 10 or under are 69051, games with review between 10 and 50 are 24474, and the ones with 50 and higher are 30621.

empty_or_zero_rows = df.select(
    (cs.numeric().is_null() | (cs.numeric() == 0)).sum(),
    (cs.string().is_null() | cs.string().is_in(["", "[]", "{}"])).sum(),
    (cs.list().is_null() | (cs.list().list.len() == 0)).sum()
)

null_summary = (
    empty_or_zero_rows
    .transpose(include_header=True, header_name="column", column_names=['empty_or_zero_rows'])
    .sort('empty_or_zero_rows', descending=True)
)

#with pl.Config(tbl_rows=-1):
#    print(null_summary)

## d. The 5 coumns with the most missing or null values in descending order are tags, movies, score_rank, metacritic_url, reviews.

max_payne = df.filter(
    pl.col("name") == "Max Payne"
)

#print(max_payne)

#print(len(df.filter(pl.col("total") >= 1000)))

#print(max_payne['tags'])

df.filter(pl.col('reviews') != "").select("name", "reviews").head(5)

print(df.schema["release_date"])

df = df.with_columns(
    release=pl.col("release_date").str.to_date("%b %d, %Y", strict=False)
)

#print(df.schema["release"])

new_date_summary = df.select(
    pl.col('release').min().alias('oldest_date'),
    pl.col('release').max().alias('latest_date')
)

#print(df.select(pl.col('release').null_count()))

#print(new_date_summary)

#print(df['release'])

monthly = (
    df.filter(pl.col("release") >= date(2020, 6, 1))
      .group_by(pl.col("release").dt.truncate("1mo").alias("month"))
      .agg(
          games=pl.len(),
          zero_review_share=(pl.col("total") == 0).mean().round(3),
      )
      .sort("month")
)
#with pl.Config(tbl_rows=-1):
#    print(monthly)

df = df.with_columns(
    label=pl.struct("positive", "negative").map_elements(
        lambda row: is_hit(row["positive"], row["negative"]),
        return_dtype=pl.Boolean,
    )
)

table = df.group_by(pl.col('release').dt.year().alias('year')).agg(
    pl.col('label').mean().alias('hit_rate'),
    games=pl.len(),
    zero_review_share=(pl.col("total") == 0).mean().round(3)).sort('year')

#with pl.Config(tbl_rows=-1):
#    print(table)

check = (df.filter((pl.col("release").dt.year() == 2022) & (pl.col("total") == 0))
           .sample(10, seed=42)
           .select("appID", "name", "release"))
print(check)
# store page: https://store.steampowered.com/app/<appID>

is_playtest = pl.col("name").str.contains("(?i)playtest")

pt = (df.group_by(pl.col("release").dt.year().alias("year"))
        .agg(games=pl.len(),
             playtests=is_playtest.sum(),
             zero_share_no_pt=(pl.col("total") == 0).filter(~is_playtest).mean().round(3),
             hit_rate_no_pt=pl.col("label").filter(~is_playtest).mean().round(3))
        .filter(pl.col("year") >= 2018)
        .sort("year"))
#print(pt)

check19 = (df.filter((pl.col("release").dt.year() == 2019) & (pl.col("total") == 0) & ~is_playtest)
             .sample(5, seed=42)
             .select("appID", "name", "release"))
print(check19)

