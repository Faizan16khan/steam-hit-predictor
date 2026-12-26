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

def add_simple_columns(games):
    games = games.with_columns(
        (~(pl.col("website").is_null()) & ~(pl.col("website") == "")).alias('has_website'),
        (~(pl.col("support_url").is_null()) & ~(pl.col("support_url") == "")).alias('has_support_url'),
        (~(pl.col("support_email").is_null()) & ~(pl.col("support_email") == "")).alias('has_support_email'),
        (~(pl.col("notes").is_null()) & ~(pl.col("notes") == "")).alias('has_notes'),
        (pl.col('required_age') > 0).alias('has_age_gate'),
    )
    return games
