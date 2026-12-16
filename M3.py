# Scratch check behind D13 (shell rows). Not part of the data pipeline.
# This script needs steam_labeled_2014_2021.parquet. It is created by running M2

import polars.selectors as cs
import polars as pl


clean_dataset = pl.read_parquet('steam_labeled_2014_2021.parquet')

print(clean_dataset.select('genres', 'developers', 'short_description').schema)

empty_rows = clean_dataset.select(
    pl.col(['genres', 'developers', 'short_description']).null_count()
)

empty_rows_counts = clean_dataset.select(
    ((pl.col("genres").is_null()) | (pl.col("genres").list.len() == 0)).sum().alias("empty_genres"),
    ((pl.col("developers").is_null()) | (pl.col("developers").list.len() == 0)).sum().alias('empty_developers'),
    ((pl.col("short_description").is_null()) | (pl.col("short_description") == "")).sum().alias('empty_short_descriptions')
)

empty_rows = clean_dataset.filter(
    (((pl.col("genres").is_null()) | (pl.col("genres").list.len() == 0)) | ((pl.col("developers").is_null()) | (pl.col("developers").list.len() == 0)) | ((pl.col("short_description").is_null()) | (pl.col("short_description") == "")))
)

print(empty_rows['label'].mean())