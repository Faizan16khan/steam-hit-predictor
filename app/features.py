FEATURES = ['name', 'required_age', 'header_image', 'website', 'support_url', 'support_email', 'windows', 'notes', 'developers', 'categories', 'genres', 'screenshots', 'release']

BANNED = ['appID', 'release_date', 'estimated_owners', 'peak_ccu', 'price', 'dlc_count', 'detailed_description', 'short_description', 'supported_languages', 'full_audio_languages', 'reviews', 'mac', 'linux', 'metacritic_score', 'metacritic_url', 'user_score', 'positive', 'negative', 'score_rank', 'achievements', 'recommendations', 'average_playtime_forever', 'average_playtime_2weeks', 'median_playtime_forever', 'median_playtime_2weeks', 'publishers', 'tags', 'movies', 'packages', 'total']

TARGET = 'label'

GENRES_TO_DROP = ['Free To Play', 'Early Access']

GENRES_TO_KEEP = ['Indie', 'Action', 'Casual', 'Adventure', 'Strategy', 'Simulation', 'RPG', 'Sports', 'Racing', 'Massively Multiplayer', 'Violent', 'Utilities', 'Gore', 'Design & Illustration', 'Education', 'Animation & Modeling', 'Video Production']

CATEGORIES_TO_DROP = ['Steam Trading Cards', 'Steam Workshop', 'Remote Play Together', 'Family Sharing', 'Steam Timeline']

CATEGORIES_TO_KEEP = ['Single-player', 'Multi-player', 'PvP', 'Online PvP', 'Co-op', 'Online Co-op', 'Shared/Split Screen', 'Shared/Split Screen PvP', 'Shared/Split Screen Co-op', 'Cross-Platform Multiplayer', 'MMO', 'Full controller support', 'Partial Controller Support', 'Tracked Controller Support', 'VR Only', 'VR Supported', 'VR Support']