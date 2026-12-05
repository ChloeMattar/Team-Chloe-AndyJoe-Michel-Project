import os
import requests  
from dotenv import load_dotenv 
import copy
import time
load_dotenv() #loads variable of env into python environment
TMDB_TOKEN = os.environ.get("TMDB_TOKEN") #Reads the environment variables, not directly .env
BASE_URL = "https://api.themoviedb.org/3" 
IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"
BACKDROP_BASE_URL = "https://image.tmdb.org/t/p/w1280"
TIMEOUT = 6  # seconds; give up instead of hanging if the API is slow

HEADERS = {
    "Authorization": f"Bearer {TMDB_TOKEN}",
    "accept": "application/json"
}

# ==============================
# RESPONSE CACHE
# Keeps successful TMDb answers in memory for a few minutes, so repeated
# searches, genre pages and movie pages don't call the API again.
# ==============================

CACHE_SECONDS = 10 * 60      # how long an answer stays valid
CACHE_MAX_ENTRIES = 500      # upper limit, so memory use stays small

_cache = {}  # {(endpoint, params): (expires_at, data)}


def _cache_key(endpoint, params):
    """Build a dictionary key from the endpoint and its parameters."""
    try:
        return (endpoint, tuple(sorted((params or {}).items())))
    except TypeError:
        return None  # parameters that can't be used as a key: don't cache


def _cache_get(key):
    """Return a copy of a cached answer that hasn't expired, or None."""
    if key is None or key not in _cache:
        return None

    expires_at, data = _cache[key]

    if time.monotonic() > expires_at:
        del _cache[key]
        return None

    # A copy, so code that changes the result can't change the cached answer
    return copy.deepcopy(data)


def _cache_set(key, data):
    """Store a successful answer, removing the oldest one when the cache is full."""
    if key is None:
        return

    if len(_cache) >= CACHE_MAX_ENTRIES:
        oldest_key = next(iter(_cache))  # dictionaries keep insertion order
        del _cache[oldest_key]

    _cache[key] = (time.monotonic() + CACHE_SECONDS, copy.deepcopy(data))

def tmdb_get(endpoint, params=None):
    """Send a GET request to TMDb and return its JSON data (cached for a few minutes)."""
    key = _cache_key(endpoint, params)

    cached = _cache_get(key)
    if cached is not None:
        return cached

    try:
        r = requests.get(BASE_URL + endpoint, 
    headers=HEADERS,
    params=params,
    timeout=TIMEOUT
    ) 
        if r.status_code != 200: 
            print("TMDb request failed. Status code:", r.status_code)
            return None
        data = r.json()
        # Ensure the API returns the expected dictionary structure
        if not isinstance(data, dict):
            print("TMDb returned an unexpected response.")
            return None
    except requests.exceptions.JSONDecodeError as error:
        print("TMDb request failed:", error)
        return None
    except requests.exceptions.RequestException as error:
        print("TMDb request failed:", error)
        return None

    # Only successful answers are cached; errors are retried next time
    _cache_set(key, data)
    return data
  

def get_genre_map():
    genres_data = tmdb_get("/genre/movie/list")
    if genres_data is None:
        return {}
    genres = genres_data.get("genres", [])
    genre_map = {}
    for genre in genres:
        genre_id = genre.get("id")
        genre_name = genre.get("name")
        genre_map[genre_id] = genre_name
    return genre_map
    

def search(query, include_error=False):
    """Return a list of items matching the query."""
    data = tmdb_get("/search/movie", params={"query": query})

    if data is None:
        if include_error:
            return None
        return[]
    genre_map = get_genre_map()
    return [{"id": x["id"], 
            "title": x.get("title", "Unknown Title"), 
            "image": IMAGE_BASE_URL + x["poster_path"] if x.get("poster_path") else None, 
            "release_date": x.get("release_date", ""), 
            "genres": [
                    genre_map.get(genre_id)
                    for genre_id in x.get("genre_ids", [])
                    if genre_id in genre_map],
            "vote_average": x.get("vote_average",None)
            }
             for x in data.get("results",[])]
    
def get_movie_certification(release_dates_data, region="LB"):
    if not isinstance(release_dates_data, dict):
        return None

    countries = release_dates_data.get("results", [])

    if not isinstance(countries, list):
        return None

    for country in countries:
        if not isinstance(country, dict):
            continue

        if country.get("iso_3166_1") != region:
            continue

        releases = country.get("release_dates", [])

        if not isinstance(releases, list):
            return None

        for release in releases:
            if not isinstance(release, dict):
                continue

            certification = release.get("certification")

            if isinstance(certification, str) and certification.strip():
                return certification.strip()

    return None


def get_movie_directors(credits_data):
    if not isinstance(credits_data, dict):
        return []

    crew = credits_data.get("crew", [])

    if not isinstance(crew, list):
        return []

    directors = []

    for person in crew:
        if not isinstance(person, dict):
            continue

        if person.get("job") != "Director":
            continue

        name = person.get("name")

        if not isinstance(name, str) or not name.strip():
            continue

        name = name.strip()

        if name not in directors:
            directors.append(name)

    return directors

def get_item(item_id):
    """Return one item by its id, or None if not found."""
    data = tmdb_get(
    f"/movie/{item_id}",
    params={"append_to_response": "credits,videos,similar,release_dates"}
    )
    if data is None:
        return None
    return {
        "id" : data["id"],
        "title" : data["title"],
        "image": IMAGE_BASE_URL + data["poster_path"] if data.get("poster_path") else None, 
         "backdrop": BACKDROP_BASE_URL + data["backdrop_path"] if data.get("backdrop_path") else None,      
        "description" : data.get("overview",""),
        "genres" : data.get("genres",[]), 
        "runtime" : data.get("runtime"), 
        "vote_average" : data.get("vote_average", None),
        "cast": data.get("credits", {}).get("cast", []),
        "directors": get_movie_directors(data.get("credits")),
        # Company names from the same /movie/{id} answer (no extra API call)
        "production_companies": [
            company["name"]
            for company in data.get("production_companies", [])
            if isinstance(company, dict) and company.get("name")
        ],
        "director_profiles": get_director_profiles(data.get("credits")),
        "release_date": data.get("release_date", ""), 
        "certification": get_movie_certification(data.get("release_dates")),
        "watch_providers": get_watch_providers(item_id),
        "trailers": [
        video for video in data.get("videos", {}).get("results", [])
        if video.get("type") == "Trailer"
        and video.get("site") == "YouTube"],
        
        "similar": [
            {"id": movie["id"], 
            "title": movie["title"], 
            "image": IMAGE_BASE_URL + movie["poster_path"] if movie.get("poster_path") else None,
            "release_date": movie.get("release_date"), 
            "vote_average": movie.get("vote_average")
            }
        
        for movie in data.get("similar", {}).get("results", [])
        ]
    }

def clean_watch_providers(providers):
    cleaned = []
    seen_ids = set()

    for provider in providers:
        if not isinstance(provider, dict):
            continue

        provider_id = provider.get("provider_id")
        provider_name = provider.get("provider_name")

        if not isinstance(provider_id, int) or isinstance(provider_id, bool) or provider_id <= 0:
            continue

        if not isinstance(provider_name, str) or not provider_name.strip():
            continue

        if provider_id in seen_ids:
            continue

        logo_path = provider.get("logo_path")

        if not isinstance(logo_path, str) or not logo_path.startswith("/") or logo_path.startswith("//"):
            logo_path = None

        # Save the provider ID to avoid duplicates
        seen_ids.add(provider_id)
        # Add the provider with its validated logo path
        cleaned.append({**provider, "logo_path": logo_path})
    
    return cleaned

def get_watch_providers(movie_id, region="LB"):
    data = tmdb_get(f"/movie/{movie_id}/watch/providers")
    if data is None:
        return None
    
    results = data.get("results", {})
    if not isinstance(results, dict):
        return None
    
    region_data = results.get(region, {})
    if not isinstance(region_data, dict):
        return None
    if not region_data:
        return {}
    streaming = region_data.get("flatrate", [])
    rental = region_data.get("rent", [])
    purchase = region_data.get("buy", [])
    
    if not isinstance(streaming, list):
        streaming = []

    if not isinstance(rental, list):
        rental = []

    if not isinstance(purchase, list):
        purchase = []
    
    streaming = clean_watch_providers(streaming)
    rental = clean_watch_providers(rental)
    purchase = clean_watch_providers(purchase)
    
    # Get the TMDb watch-availability link for the selected region
    watch_link = region_data.get("link")

    # Keep only links with the expected TMDb HTTPS URL prefix
    if not isinstance(watch_link, str) or not watch_link.startswith("https://www.themoviedb.org/"):
        watch_link = None
    
    # Return the cleaned providers and validated watch link
    return {"flatrate": streaming, "rent": rental, "buy": purchase, "link": watch_link}


def get_director_profiles(credits_data):
    if not isinstance(credits_data, dict):
        return []

    crew = credits_data.get("crew", [])

    if not isinstance(crew, list):
        return []

    directors = []
    seen_ids = set()

    for person in crew:
        if not isinstance(person, dict):
            continue

        if person.get("job") != "Director":
            continue

        name = person.get("name")
        person_id = person.get("id")

        if not isinstance(name, str) or not name.strip():
            continue

        if not isinstance(person_id, int) or isinstance(person_id, bool):
            continue

        if person_id <= 0:
            continue

        if person_id in seen_ids:
            continue

        seen_ids.add(person_id)

        directors.append({
            "id": person_id,
            "name": name.strip()
        })

    return directors