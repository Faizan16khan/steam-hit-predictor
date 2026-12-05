# Scratch check behind D13 (shell rows). Not part of the data pipeline.
# This script needs steam_labeled_2014_2021.parquet. It is created by running M2

import polars.selectors as cs

#Load steam_labeled_2014_2021.parquet. ✅ 39,876 rows.
#Check the types first: print the data types of genres, developers and short_description. "Empty" means different things for a list (length 0) and a string (""), and either could also be null. You handled all three cases in M1's empty-value summary.
#Count empty rows for each of the three columns separately.
#Count rows where all three are empty at once. These are your shell rows.
#If the "all three" count is close to each separate count, they're the same rows (that answers the open question in P3).
#Compare the hit rate of shell rows vs all other rows.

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

