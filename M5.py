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
#print(f'The number of unique genres are: {genres.n_unique()}')



#with pl.Config(tbl_rows=-1):
#    print(f'The number of genres in game are: {genres.value_counts(sort=True)}')

genres_in_games = genres.value_counts(sort=True).filter(pl.col('count') >= 100,
                                                                 ~pl.col('genres').is_in(GENRES_TO_DROP))

#with pl.Config(tbl_rows=-1):
#   print(genres_in_games)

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
