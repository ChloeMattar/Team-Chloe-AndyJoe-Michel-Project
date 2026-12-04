import random
from turtle import title
import uuid
import time
from api_client import tmdb_get
from discovery import get_suggested_movies, format_movie
from threading import Lock
# Temporarily store retrieved movie information
battle_movie_cache = {}
battle_cache_lock = Lock()
CACHE_DURATION = 300
MAX_CACHE_SIZE = 100

def get_valid_movie_ids(movies):
    if not isinstance(movies, list):
        return []

    movie_ids = []
    seen_ids = set()

    for movie in movies:
        if not isinstance(movie, dict):
            continue

        movie_id = movie.get("id")

        if type(movie_id) is not int or movie_id <= 0:
            continue
        
        title = movie.get("title")

        if not isinstance(title, str) or not title.strip():
            continue

        if movie_id in seen_ids:
            continue

        seen_ids.add(movie_id)
        movie_ids.append(movie_id)

    return movie_ids

def get_battle_candidates(count=5):

    if type(count) is not int or not (2 <= count <= 20):
        return []
    
    movies = get_suggested_movies()
    
    if movies is None:
        return None
    movies_ids = get_valid_movie_ids(movies)
    
    if len(movies_ids) < 2:
        return []
    return random.sample(movies_ids, min(count, len(movies_ids)))

def create_battle(count=5):
    movie_ids = get_battle_candidates(count)
    if movie_ids is None:
        return None
    
    if len(movie_ids) < 2:
        return {}

    battle = {
        "battle_id": uuid.uuid4().hex,
        "movie_ids": movie_ids,
        "current_winner": movie_ids[0],
        "next_index": 1,
        "completed": False
    }
    
    return battle

def get_current_match(battle):
    if not isinstance(battle, dict) or not battle or battle.get("completed"):
        return None
    movie_ids = battle.get("movie_ids")
    next_index = battle.get("next_index")
    current_winner = battle.get("current_winner")

    if not isinstance(movie_ids, list) or type(next_index) is not int or next_index < 1 or next_index >= len(movie_ids):
        return None

    if type(current_winner) is not int or current_winner <= 0:
        return None
    
    if current_winner not in movie_ids[:next_index]:
        return None
        
    next_movie_id = movie_ids[next_index]

    if type(next_movie_id) is not int or next_movie_id <= 0:
        return None

    if current_winner == next_movie_id:
        return None

    return (current_winner, next_movie_id)

def select_movie(battle, selected_movie_id):
    current_match = get_current_match(battle)

    if current_match is None:
        return None
    
    if type(selected_movie_id) is not int or selected_movie_id <= 0:
        return None
    
    if selected_movie_id not in current_match:
        return None

    battle["current_winner"] = selected_movie_id
    battle["next_index"] += 1
    
    if battle["next_index"] >= len(battle["movie_ids"]):
        battle["completed"] = True
        
    return battle

def get_battle_movie(movie_id):
    if type(movie_id) is not int or movie_id <= 0:
        return None
    
    with battle_cache_lock:
        # Check if the movie is in the cache
        if movie_id in battle_movie_cache:
            cached_movie = battle_movie_cache[movie_id]["movie"]
            timestamp = battle_movie_cache[movie_id]["timestamp"]
            if time.monotonic() - timestamp < CACHE_DURATION:
                return cached_movie

            del battle_movie_cache[movie_id]
        
    movie = tmdb_get(f"/movie/{movie_id}")
    
    if not isinstance(movie, dict):
        return None
    # Ensure the returned movie ID is valid and matches the requested ID
    if type(movie.get("id")) is not int or movie.get("id") != movie_id:
        return None
    
    title = movie.get("title")
    if not isinstance(title, str) or not title.strip():
        movie["title"] = "Unknown Title"
        
    poster_path = movie.get("poster_path")
    if not isinstance(poster_path, str) or not poster_path.startswith("/") or poster_path.startswith("//"):
        movie["poster_path"] = None
        
    release_date = movie.get("release_date")
    if not isinstance(release_date, str) or len(release_date) < 4:
        movie["release_date"] = ""
        
    rating = movie.get("vote_average")
    if type(rating) not in (int, float) or not (0 <= rating <= 10):
        movie["vote_average"] = None
    
    # Genres are not needed for Movie Battle
    movie["genre_ids"] = []
    formatted_movie = format_movie(movie, {})
    if formatted_movie is None:
        return None
    
    # Add the movie to the cache
    with battle_cache_lock:

        # Remove the oldest cached movie if the cache is full
        if movie_id not in battle_movie_cache and len(battle_movie_cache) >= MAX_CACHE_SIZE:
            oldest_movie_id = min(
                battle_movie_cache,
                key=lambda k: battle_movie_cache[k]["timestamp"]
            )
            del battle_movie_cache[oldest_movie_id]

        # Store the movie and its timestamp
        battle_movie_cache[movie_id] = {
            "movie": formatted_movie,
            "timestamp": time.monotonic()
        }

    return formatted_movie

def get_battle_winner(battle):
    if not isinstance(battle, dict) or battle.get("completed") is not True:
        return None
    movie_ids = battle.get("movie_ids")
    next_index = battle.get("next_index")
    current_winner = battle.get("current_winner")
    
    if not isinstance(movie_ids, list) or len(movie_ids) < 2:
        return None
    
    if type(next_index) is not int or next_index != len(movie_ids):
        return None
    
    if type(current_winner) is not int or current_winner <= 0:
        return None
    if current_winner not in movie_ids:
        return None

    return get_battle_movie(current_winner)