import polars as pl
from app.features import GENRES_TO_KEEP

def add_genre_columns(games):
    games = games.with_columns(
        pl.col('genres').list.contains(x)
        .alias(f'genre_{x}') for x in GENRES_TO_KEEP
        )
    return games