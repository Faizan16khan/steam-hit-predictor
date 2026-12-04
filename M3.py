# This script needs steam_labeled_2014_2021.parquet. It is created by running M2


import polars as pl


clean_dataset = pl.read_parquet('steam_labeled_2014_2021.parquet')



