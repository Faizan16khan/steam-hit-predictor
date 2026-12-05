# This script needs steam_prepared.parquet. It is created by running M1

import polars as pl
from datetime import date

df = pl.read_parquet('steam_prepared.parquet')

is_playtest = pl.col("name").str.contains("(?i)playtest")

step_n_rows_count = [('Loaded', df.height)]

playtest_removed = df.filter(~is_playtest)
step_n_rows_count.append(('Playtest Removed', playtest_removed.height))

post_2014 = playtest_removed.filter(pl.col("release").dt.year() >= 2014)
step_n_rows_count.append(('Pre 2014 Removed', post_2014.height))

post_2014_pre_2021 = post_2014.filter(pl.col("release") < date(2021, 4, 1))
step_n_rows_count.append(('Between 2014 and April 2021', post_2014_pre_2021.height))

no_shells = post_2014_pre_2021.filter(~(((pl.col("genres").is_null()) | (pl.col("genres").list.len() == 0)) | ((pl.col("developers").is_null()) | (pl.col("developers").list.len() == 0)) | ((pl.col("short_description").is_null()) | (pl.col("short_description") == ""))))
step_n_rows_count.append(('Shell rows dropped', no_shells.height))

hits_btw_2014_2021 = post_2014_pre_2021.filter(pl.col('label') == True)
num_of_hits = len(hits_btw_2014_2021)
hit_rate = num_of_hits/len(post_2014_pre_2021)

#print(step_n_rows_count)
#print(hit_rate)

clean_dataset = no_shells

by_year_tbl = (clean_dataset.group_by(pl.col('release').dt.year().alias('year')).agg(
    games = pl.len(),
    hit_rate = pl.col('label').mean().round(3),
    games_with_50_or_more_reviews = (pl.col('total') >= 50).mean(),
    games_with_80perc_positive_among_50_plus = ((pl.col('positive'))/(pl.col('total')) >= 0.8).filter(pl.col('total') >= 50).mean().round(3)
).sort('year'))

#with pl.Config(tbl_rows=-1):
#    print(by_year_tbl)

clean_dataset.write_parquet("steam_labeled_2014_2021.parquet")

