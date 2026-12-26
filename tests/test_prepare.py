# Game A: [Action, Indie], which tests Check 2
# Game B: [Indie, Movie, Free To Play], which tests Check 3
# Game C: [Movie], which tests Check 4

import polars as pl
import polars.selectors as cs
from app.features import GENRES_TO_KEEP
from app.prepare import add_genre_columns
from app.features import CATEGORIES_TO_KEEP
from app.prepare import add_category_columns
from app.prepare import add_simple_columns


table = pl.DataFrame({'name': ['Game A', 'Game B', 'Game C'], 'genres': [['Action', 'Indie'], ['Indie', 'Movie', 'Free To Play'], ['Movie']]})

category_table = pl.DataFrame({'name': ['Game A', 'Game B', 'Game C'], 'categories': [['Single-player', 'Full controller support'], ['Multi-player', 'Steam Achievements', 'Family Sharing'], ['Steam Trading Cards']]})

simple_games_table = pl.DataFrame({'name': ['Game A', 'Game B', 'Game C'], 'website': ["https://a.com", "", None], 'support_url': ["", 'https://help.b.com', None], 'support_email': [None, "help@b.com", ""], 'notes': ["Mild Violence", None, ""], 'required_age': [0, 17, 0]})

result = add_genre_columns(table)

category_result = add_category_columns(category_table)

simple_games_result = add_simple_columns(simple_games_table)

# Check 1: the function adds exactly 17 new columns, one per genre in GENRES_TO_KEEP
def test_17_genres_columns_added_for_every_game():
    assert result.width - table.width == len(GENRES_TO_KEEP)

# Check 2: a game with genres [Action, Indie] should have columns genre_Action and genre_Indie True, and the rest False
def test_present_genres_are_yes_rest_are_no():
    assert (result['genre_Action'][0] == 1 and result['genre_Indie'][0] == 1) and sum(result.select(cs.starts_with('genre_')).row(0)) == 2

# Check 3: a genre that isn't on the keep list [Movie, Free To Play]. It should not get a column. No column named genre_Movie or genre_Free To Play gets created
def test_genres_not_on_keep_list_not_get_columns():
    assert 'genre_Movie' not in result.columns and 'genre_Free To Play' not in result.columns

# Check 4: a game with only rare genres stays, with all 17 columns False, and the number of rows going in equals the number coming out
def test_rare_genre_has_the_rest_genres_0():
    assert 'genre_Movie' not in result.columns and sum(result.select(cs.starts_with('genre_')).row(2)) == 0
    assert result.height == table.height

# Check 5: the function adds exactly 17 new columns, one per category in CATEGORIES_TO_KEEP
def test_17_categories_columns_added_for_every_game():
    assert category_result.width - category_table.width == len(CATEGORIES_TO_KEEP)

# Check 6: a game with categories [Single-player, Full controller support] should have columns category_Single-player and category_Full controller support True, and the rest False
def test_present_categories_are_yes_rest_are_no():
    assert (category_result['category_Single-player'][0] == 1 and category_result['category_Full controller support'][0] == 1) and sum(category_result.select(cs.starts_with('category_')).row(0)) == 2

# Check 7: a category that isn't on the keep list [Steam Achievements, Family Sharing]. It should not get a column. No column named category_Steam Achievements or category_Family Sharing gets created
def test_categories_not_on_keep_list_not_get_columns():
    assert 'category_Steam Achievements' not in category_result.columns and 'category_Family Sharing' not in category_result.columns

# Check 8: a game with only rare categories stays, with all 17 columns False, and the number of rows going in equals the number coming out
def test_rare_category_has_the_rest_categories_0():
    assert 'category_Steam Trading Cards' not in category_result.columns and sum(category_result.select(cs.starts_with('category_')).row(2)) == 0
    assert category_result.height == category_table.height

# Check 9: the simple columns function adds exactly 5 new columns, one per column
def test_5_simple_columns_added():
    assert simple_games_result.width - simple_games_table.width == 5

# Check 10: only the new 5 columns are kept for Game A
def test_game_a_simple_columns():
    assert simple_games_result.select(cs.starts_with('has_')).row(0) == (True, False, False, True, False)

# Check 11: only the new 5 columns are kept for Game B
def test_game_b_simple_columns():
    assert simple_games_result.select(cs.starts_with('has_')).row(1) == (False, True, True, False, True)

# Check 12: only the new 5 columns are kept for Game C
def test_game_c_simple_columns():
    assert simple_games_result.select(cs.starts_with('has_')).row(2) == (False, False, False, False, False)
    assert simple_games_result.height == simple_games_table.height




