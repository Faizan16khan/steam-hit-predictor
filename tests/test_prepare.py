# Game A: [Action, Indie], which tests Check 2
# Game B: [Indie, Movie, Free To Play], which tests Check 3
# Game C: [Movie], which tests Check 4

import polars as pl
import polars.selectors as cs
from app.features import GENRES_TO_KEEP
from app.prepare import add_genre_columns


# Check 1: the function adds exactly 17 new columns, one per genre in GENRES_TO_KEEP

# Check 2: a game with genres [Action, Indie] should have columns genre_Action and genre_Indie True, and the rest False

# Check 3: a genre that isn't on the keep list [Movie, Free To Play]. It should not get a column. No column named genre_Movie or genre_Free To Play gets created

# Check 4: a game with only rare genres stays, with all 17 columns False, and the number of rows going in equals the number coming out



table = pl.DataFrame({'name': ['Game A', 'Game B', 'Game C'], 'genres': [['Action', 'Indie'], ['Indie', 'Movie', 'Free To Play'], ['Movie']]})

result = add_genre_columns(table)

# Check 1:
def test_17_genres_columns_added_for_every_game():
    assert result.width - table.width == len(GENRES_TO_KEEP)

# Check 2:
def test_present_genres_are_yes_rest_are_no():
    assert (result['genre_Action'][0] == 1 and result['genre_Indie'][0] == 1) and sum(result.select(cs.starts_with('genre_')).row(0)) == 2

# Check 3:
def test_genres_not_on_keep_list_not_get_columns():
    assert 'genre_Movie' not in result.columns and 'genre_Free To Play' not in result.columns

# Check 4:
def test_rare_genre_has_the_rest_genres_0():
    assert 'genre_Movie' not in result.columns and sum(result.select(cs.starts_with('genre_')).row(2)) == 0
    assert result.height == table.height