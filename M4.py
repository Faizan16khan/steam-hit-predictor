# This script needs steam_labeled_2014_2021.parquet. It is created by running M2
# Split sizes and hit rates for D14

from app.split import split_by_date
import polars as pl

clean_dataset = pl.read_parquet('steam_labeled_2014_2021.parquet')

train, validate, test = split_by_date(clean_dataset)

hits_in_train = round(train['label'].mean(), 3)
hits_in_validate = round(validate['label'].mean(), 3)
hits_in_test = round(test['label'].mean(), 3)

print(f'hit rate in training set: {hits_in_train}')
print(f'hit rate in validation set: {hits_in_validate}')
print(f'hit rate in testing set: {hits_in_test}')

print(f'hits in training set: {train['label'].sum()}')
print(f'hits in validation set: {validate['label'].sum()}')
print(f'hits in testing set: {test['label'].sum()}')

print(f'games in training set: {len(train['label'])}')
print(f'games in validation set: {len(validate['label'])}')
print(f'games in testing set: {len(test['label'])}')