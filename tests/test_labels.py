# tests/test_labels.py
from app.labels import is_hit


def test_big_loved_game_is_hit():
    # 5,000 reviews, 90% positive
    assert is_hit(positive=4500, negative=500) is True


def test_big_disliked_game_is_not_hit():
    # 2,000 reviews, 55% positive
    assert is_hit(positive=1100, negative=900) is False

def test_zero_review_game_is_not_hit():
    # 0 reviews
    assert is_hit(positive=0, negative=0) is False

def test_small_loved_game_is_not_hit():
    # 49 reviews, 90% positive
    assert is_hit(positive=44, negative=5) is False

def test_50_reviews_80_positive_is_hit():
    # 50 reviews, 80% positve
    assert is_hit(positive=40, negative=10) is True

def test_moderate_liked_game_is_not_hit():
    # 51 reviews, 78% positive
    assert is_hit(positive=40, negative=11) is False

def test_big_almost_loved_game_is_not_hit():
    # 3000 reviews, 79.97% positive
    assert is_hit(positive=2399, negative=601) is False

def test_moderate_barely_loved_game_is_hit():
    # 51 reviews, 80.39% positive
    assert is_hit(positive=41, negative=10) is True

def test_almost_moderate_barely_loved_game_is_not_hit():
    # 49 reviews, 81.63% positive
    assert is_hit(positive=40, negative=9) is False

def test_almost_moderate_almost_loved_game_is_not_hit():
    # 49 reviews, 79.59% positive
    assert is_hit(positive=39, negative=10) is False

def test_big_barely_loved_game_is_hit():
    # 3000 reviews, 80.03% positive
    assert is_hit(positive=2401, negative=599) is True

def test_moderate_loved_game_is_hit():
    # 51 reviews, 96.07% positive
    assert is_hit(positive=49, negative=2) is True

def test_big_liked_game_is_not_hit():
    # 5000 reviews, 79% positive
    assert is_hit(positive=3950, negative=1050) is False


def test_big_liked_game_is_hit():
    # 5000 reviews, 81% positive
    assert is_hit(positive=4050, negative=950) is True