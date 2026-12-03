from api_client import tmdb_get, get_genre_map, IMAGE_BASE_URL
import random


# Discover movies
def format_movie(movie_details, genre_map): # made for reusing it
    genre_names = []
    for genre_id in movie_details.get("genre_ids", []): # Convert genre ID to genre name
        genre_name = genre_map.get(genre_id)
        if genre_name:
            genre_names.append(genre_name)

    movie_dict = { # Movie fields details
        "id": movie_details.get("id"),
        "title": movie_details.get("title", "Unknown Title"),
        "image": IMAGE_BASE_URL + movie_details["poster_path"] if movie_details.get("poster_path") else None,
        "release_date": movie_details.get("release_date", ""),
        "vote_average": movie_details.get("vote_average", None),
        "genres": genre_names
    }

    return movie_dict

def discover_by_genre(genre_id, page=1, include_pagination=False):
    # Send a GET request to TMDb with the genre and page number
    params = {"with_genres": genre_id, "page": page}
    data = tmdb_get("/discover/movie", params)
    # Handle API request failures
    if data is None:
        if include_pagination:
            return [], None
        return []
    # Extract movie results and retrieve genre names
    results = data.get("results", [])
    genre_map = get_genre_map()
    movies = []
    # Format movies using the existing reusable function
    for movie_details in results:
        movies.append(format_movie(movie_details, genre_map))
    # Get the total pages without exceeding TMDb's limit
    total_pages = min(data.get("total_pages", 0), 500)
    # Return movies and pagination information when requested
    if include_pagination:
        return movies, total_pages
    # Preserve the original return format
    return movies

mood_genres = {
    "happy": [35, 10751],
    "emotional": [18],
    "romantic": [10749],
    "scary": [27, 53],
    "adventurous": [28, 12],
    "mind_bending": [9648, 878]
}

def discover_by_mood(mood, page=1, include_pagination=False):
    mood = mood.lower()
    genre_ids = mood_genres.get(mood)
    # Handle invalid moods
    if genre_ids is None:
        if include_pagination:
            return [], 0
        return []
    genres = [] #Stores the retrieved movies
    seen_ids = set() #Stores movie IDs to prevent duplicates on the current page
    total_pages = 0 #Stores the highest number of accessible pages
    # Retrieve movies from each genre associated with the mood
    for genre_id in genre_ids:  #loop through every genre associated with the selected mood.
        if include_pagination:
            movies, genre_total_pages = discover_by_genre(genre_id, page, include_pagination=True)
            # Handle API request failures
            if genre_total_pages is None:
                total_pages = None
            # Keep the highest number of pages among the genres
            elif total_pages is not None:
                total_pages = max(total_pages, genre_total_pages)
        else:
            movies = discover_by_genre(genre_id, page)
        # Prevent duplicate movies on the same page
        for movie in movies:
            if movie["id"] not in seen_ids:
                genres.append(movie)
                seen_ids.add(movie["id"])
    # Return movies and pagination information if requested
    if include_pagination:
        return genres, total_pages
    # Preserve the original return format
    return genres

def get_random_movie():
    data = tmdb_get("/discover/movie")
    if data is None:
        return None
    total_pages = data.get("total_pages", 0)
    if total_pages == 0:
        return None
    random_page = random.randint(1, min(total_pages, 500))
    data = tmdb_get("/discover/movie", {"page": random_page})
    if data is None:
        return None
    results = data.get("results", [])
    if not results:
        return None
    genre_map = get_genre_map()
    movie_details = random.choice(results)
    return format_movie(movie_details, genre_map)

def get_recommendations(movie_id, include_error=False):
    data = tmdb_get(f"/movie/{movie_id}/recommendations")
    if data is None:
        if include_error:
            return None
        return []
    results = data.get("results", [])
    recommended_movie = []
    genre_map = get_genre_map()
    for movie_recommend in results:
        recommended_movie.append(format_movie(movie_recommend, genre_map)) # access reusable function
    return recommended_movie


def get_multiple_recommendations(movie_ids):
    movie_ids = list(dict.fromkeys(movie_ids))

    if not movie_ids:
        return []
    
    combined_movies={}
    recommendation_counts={}
    failed_requests=0
    for movie_id in movie_ids: 
        recommendations= get_recommendations(movie_id, include_error=True) 
        seen_ids = set()
        if recommendations is None: 
            failed_requests +=1
            continue
        for recommendation in recommendations: 
            recommended_id = recommendation["id"]
            if recommended_id in seen_ids:
                continue
            seen_ids.add(recommended_id)
            if recommended_id in movie_ids: 
                continue 
            combined_movies[recommended_id] = recommendation
            if recommended_id in recommendation_counts:
                recommendation_counts[recommended_id] += 1
            else:
                recommendation_counts[recommended_id] = 1
    if failed_requests == len(movie_ids):
        return None
    ranked_movies = sorted(
    combined_movies.values(),
    key=lambda movie: ( recommendation_counts[movie["id"]],movie.get("vote_average") or 0),
    reverse=True
     )
    return ranked_movies

# Search by actor - director
def search_person(name, include_error=False): # made for reusability in actor and director
    params = {"query": name}
    data = tmdb_get("/search/person", params)
    # Distinguish API failures from empty search results
    if data is None:
        if include_error:
            return None
        return []
    results = data.get("results", [])
    return results

def search_actor(name, page=1, include_pagination=False):
    results = search_person(name, include_error=True)
    # Handle person search API failure
    if results is None:
        if include_pagination:
            return [], None
        return []
    movies = []
    seen_ids = set()
    genre_map = get_genre_map()
    api_failed = False
    for actor in results:
        if actor.get("known_for_department") == "Acting":
            actor_id = actor.get("id")
            if actor_id is None:
                continue
            data = tmdb_get(f"/person/{actor_id}/movie_credits", None)
            # Record the API failure and continue with other actors
            if data is None:
                api_failed = True
                continue
            for movie in data.get("cast", []):
                movie_id = movie.get("id")
                if movie_id is not None and movie_id not in seen_ids:
                    movies.append(format_movie(movie, genre_map))
                    seen_ids.add(movie_id)
    # Apply pagination after removing duplicate movies
    if include_pagination:
        movies_per_page = 20
        # Calculate the total number of pages
        total_pages = (len(movies) + movies_per_page - 1) // movies_per_page
        # Calculate the start and end positions of the requested page
        start = (page - 1) * movies_per_page
        end = start + movies_per_page
        # Return only the movies on the requested page and total pages
        # Pagination information is unreliable if an API request failed
        if api_failed:
            return movies[start:end], None
        return movies[start:end], total_pages
    # Preserve the original return format
    return movies

def search_director(name, page=1, include_pagination=False):
    results = search_person(name, include_error=True)
    # Handle person search API failure
    if results is None:
        if include_pagination:
            return [], None
        return []
    movies = []
    seen_ids = set()
    genre_map = get_genre_map()
    api_failed = False
    for director in results:
        if director.get("known_for_department") == "Directing":
            director_id = director.get("id")
            if director_id is None:
                continue
            data = tmdb_get(f"/person/{director_id}/movie_credits", None)
            if data is None:
                api_failed = True
                continue
            for movie in data.get("crew", []):
                if movie.get("job") == "Director":
                    movie_id = movie.get("id")
                    if movie_id is not None and movie_id not in seen_ids:
                        movies.append(format_movie(movie, genre_map))
                        seen_ids.add(movie_id)
    # Apply pagination after removing duplicate movies
    if include_pagination:
        movies_per_page = 20
        # Calculate the total number of pages
        total_pages = (len(movies) + movies_per_page - 1) // movies_per_page
        # Calculate the start and end positions of the requested page
        start = (page - 1) * movies_per_page
        end = start + movies_per_page
        # Return movies from the requested page and total pages
        # Pagination information is unreliable if an API request failed
        if api_failed:
            return movies[start:end], None
        return movies[start:end], total_pages
    # Preserve the original return format
    return movies

def get_suggested_movies():
    # Retrieve popular movies from TMDb
    data = tmdb_get("/movie/popular", {"page": 1})

    # Handle API failures
    if data is None:
        return None

    # Get genre names, converts genre IDs into readable names.
    genre_map = get_genre_map()

    suggested_movies = []

    # Select up to 20 movies with posters
    for movie in data.get("results", []):
        if movie.get("id") and movie.get("poster_path"):
            suggested_movies.append(
                format_movie(movie, genre_map)
            )
        if len(suggested_movies) == 20:
            break

    return suggested_movies


def get_trending_movies():
    # Retrieve this week's trending movies from TMDb
    data = tmdb_get("/trending/movie/week", {"page": 1})

    # Handle API failures
    if data is None:
        return None

    # Get genre names
    genre_map = get_genre_map()

    trending_movies = []

    # Select up to 20 movies with posters
    for movie in data.get("results", []):
        if movie.get("id") and movie.get("poster_path"):
            trending_movies.append(
                format_movie(movie, genre_map)
            )

        if len(trending_movies) == 20:
            break

    return trending_movies

def get_group_recommendations(group_preferences):
    from advanced_filters import get_filtered_movies
    genre_frequency = {}
    if not group_preferences:
        return []
    for preferences in group_preferences:
        for genre_id in set(preferences):
            genre_frequency[genre_id] = genre_frequency.get(genre_id, 0) + 1

    combined_movies = {}
    successful_requests = 0
    for genre_id in genre_frequency:
        movies = get_filtered_movies(genre_id=genre_id)
        if movies is None:
            continue
        successful_requests += 1
        for movie in movies:
            movie_id = movie["id"]

            if movie_id not in combined_movies:
                combined_movies[movie_id] = {"movie": movie, "matched_genres": set() }

            combined_movies[movie_id]["matched_genres"].add(genre_id)

    if genre_frequency and successful_requests == 0:
        return None
    ranked_movies = []

    for entry in combined_movies.values():
        score = 0

        for preferences in group_preferences:
            if entry["matched_genres"].intersection(preferences):
                score += 1

        entry["movie"]["group_score"] = score
        ranked_movies.append(entry["movie"])

    ranked_movies.sort(
        key=lambda movie: (
            movie["group_score"],
            movie.get("vote_average") or 0
        ),
        reverse=True
    )

    return ranked_movies