from datetime import date
import polars as pl

def split_by_date(games):
    train = (games.filter(pl.col("release") < date(2019, 1, 1)))
    validate = (games.filter((pl.col("release") >= date(2019, 1, 1)) & (pl.col('release') < date(2020, 1, 1))))
    test = (games.filter(pl.col("release") >= date(2020, 1, 1)))
    return train, validate, test