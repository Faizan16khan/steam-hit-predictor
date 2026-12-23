import polars as pl
from app.features import GENRES_TO_KEEP
from app.features import CATEGORIES_TO_KEEP

def add_genre_columns(games):
    games = games.with_columns(
        pl.col('genres').list.contains(x)
        .alias(f'genre_{x}') for x in GENRES_TO_KEEP
        )
    return games

def add_category_columns(games):
    games = games.with_columns(
            pl.col('categories').list.contains(x)
            .alias(f'category_{x}') for x in CATEGORIES_TO_KEEP
            )
    return games