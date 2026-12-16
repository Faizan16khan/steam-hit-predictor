from app.split import split_by_date
import polars as pl
from datetime import date

dataset = pl.read_parquet("steam_labeled_2014_2021.parquet")

train, validate, test = split_by_date(dataset)


# Check 1: every training game is released before every validation game
def test_training_games_released_before_validation_games():
    assert train['release'].max() < validate['release'].min()

# Check 2: every validation game is released before the test game
def test_validation_games_released_before_testing_games():
    assert validate['release'].max() < test['release'].min()

# Check 3: no game is lost and the total split count should equal the size of the clean dataset.
def test_no_games_are_lost_in_splits():
    assert len(train) + len(validate) + len(test) == len(dataset)

# Check 4: train's latest date is before Jan 1, 2019, AND validation's earliest date is on or after Jan 1, 2019
def test_train_is_before_jan_1_2019_and_validate_is_on_after_jan_1_2019():
    assert train['release'].max() < date(2019, 1, 1) and validate['release'].min() >= date(2019, 1, 1)

# Check 5: validate's latest date is before Jan 1, 2020, AND test's earliest date is on or after Jan 1, 2020
def test_validate_is_before_jan_1_2020_and_test_is_on_after_jan_1_2020():
    assert validate['release'].max() < date(2020, 1, 1) and test['release'].min() >= date(2020, 1, 1)


