# This script converts genres and other categorical variables into factors
# This script needs steam_labeled_2014_2021.parquet. It is created by running M2

from app.split import split_by_date
import polars as pl
from app.features import GENRES_TO_DROP
from app.features import GENRES_TO_KEEP
from app.features import CATEGORIES_TO_DROP
from app.features import CATEGORIES_TO_KEEP
import polars.selectors as cs

clean_dataset = pl.read_parquet('steam_labeled_2014_2021.parquet')
training_data, validation_data, testing_data = split_by_date(clean_dataset)

genres = training_data['genres'].explode()

genres_in_games = genres.value_counts(sort=True).filter(pl.col('count') >= 100,
                                                                 ~pl.col('genres').is_in(GENRES_TO_DROP))
FEATURES_TO_KEEP = genres_in_games['genres'].to_list()

training_data = training_data.with_columns(
   pl.col('genres').list.contains(x)
   .alias(f'genre_{x}') for x in GENRES_TO_KEEP
)

categories = training_data['categories'].explode()

categories_in_games = categories.value_counts(sort=True)

with pl.Config(tbl_rows=-1):
    print(categories_in_games)

categories_in_games_to_be_dropped = categories.value_counts(sort=True).filter(pl.col('categories').is_in(CATEGORIES_TO_DROP))

with pl.Config(tbl_rows=-1):
    print(categories_in_games_to_be_dropped)

categories_in_games_to_keep = categories.value_counts(sort=True).filter(pl.col('categories').is_in(CATEGORIES_TO_KEEP))

with pl.Config(tbl_rows=-1):
    print(categories_in_games_to_keep)

empty_cats_counts = training_data.select(
    (~(pl.col("header_image").is_null()) & ~(pl.col("header_image") == "")).mean().alias("has_header_images"),
    (~(pl.col("website").is_null()) & ~(pl.col("website") == "")).mean().alias('has_website'),
    (~(pl.col("support_url").is_null()) & ~(pl.col("support_url") == "")).mean().alias('has_support_url'),
    (~(pl.col("support_email").is_null()) & ~(pl.col("support_email") == "")).mean().alias('has_support_email'),
    (~(pl.col("notes").is_null()) & ~(pl.col("notes") == "")).mean().alias('has_notes'),
    pl.col('windows').mean().alias('has_windows'),
)


notes_by_year_tbl = (training_data.group_by(pl.col('release').dt.year().alias('year')).agg(
    games_w_notes = (~(pl.col("notes").is_null()) & ~(pl.col("notes") == "")).mean(),
).sort('year'))

screenshots_median_by_year_tbl = (training_data.group_by(pl.col('release').dt.year().alias('year')).agg(
    games_w_screenshots = pl.col("screenshots").list.len().median(),
).sort('year'))

with pl.Config(tbl_rows=-1):
    print(screenshots_median_by_year_tbl)