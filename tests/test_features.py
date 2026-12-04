from app.features import FEATURES, BANNED, TARGET, GENRES_TO_DROP, CATEGORIES_TO_DROP

combined_list = FEATURES + BANNED + [TARGET]

ALL_COLUMNS = ['name', 'required_age', 'header_image', 'website', 'support_url', 'support_email', 'windows', 'notes', 'developers', 'categories', 'genres', 'screenshots', 'release', 'appID', 'release_date', 'estimated_owners', 'peak_ccu', 'price', 'dlc_count', 'detailed_description', 'short_description', 'supported_languages', 'full_audio_languages', 'reviews', 'mac', 'linux', 'metacritic_score', 'metacritic_url', 'user_score', 'positive', 'negative', 'score_rank', 'achievements', 'recommendations', 'average_playtime_forever', 'average_playtime_2weeks', 'median_playtime_forever', 'median_playtime_2weeks', 'publishers', 'tags', 'movies', 'packages', 'total', 'label']

def test_no_overlap():
    assert set(FEATURES).isdisjoint(BANNED)

def test_target_not_a_feature():
    assert TARGET not in FEATURES

def test_every_column_accounted_once():
    assert set(combined_list) == set(ALL_COLUMNS)
    assert len(combined_list) == 44
