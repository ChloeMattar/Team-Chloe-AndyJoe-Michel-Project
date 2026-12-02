from api_client import tmdb_get, get_genre_map
from discovery import format_movie
from discovery_validators import validate_genre_id, validate_page

def validate_release_year(year):
    if year is None or str(year).strip() =="":
        return True
    year_text = str(year).strip()
    if(year_text.isascii() and year_text.isdigit() and len(year_text) == 4 and 1800 <= int(year_text) <= 2100):
        return True
    return False

def validate_min_rating(rating):
    if rating is None or str(rating).strip() == "":
        return True
    rating_text = str(rating).strip()
    if(rating_text.isascii() and rating_text.replace('.', '', 1).isdigit() and 0 <= float(rating_text) <= 10):
        return True
    return False

def validate_original_language(language):
    if language is None or str(language).strip() == "":
        return True
    language_text=str(language).strip()
    if (language_text.isascii() and language_text.isalpha() and len(language_text) == 2):
        return True
    return False

def validate_optional_genre_id(genre_id):
    if genre_id is None or str(genre_id).strip() == "":
        return True
    return validate_genre_id(str(genre_id).strip())


def get_filtered_movies(year=None, page=1, min_rating=None, language=None, genre_id=None, include_pagination=False):
    if not validate_release_year(year):
        raise ValueError("Invalid release year")
    
    if not validate_min_rating(min_rating):
        raise ValueError("Invalid minimum rating")
    
    if not validate_original_language(language):
        raise ValueError("Invalid original language")
    
    if not validate_optional_genre_id(genre_id):
        raise ValueError("Invalid genre id")
    
    if not validate_page(str(page).strip()):
        raise ValueError("Invalid page number")
    
    params = {"page": int(str(page).strip())}
    # Add the year only if it was provided
    if year is not None and str(year).strip() != "":
        params["primary_release_year"] = int(str(year).strip())
        
    if min_rating is not None and str(min_rating).strip() !="":
        params["vote_average.gte"]=float(str(min_rating).strip())
        
    if language is not None and str(language).strip() !="":
        params["with_original_language"] = str(language).strip().lower()
        
    if genre_id is not None and str(genre_id).strip() !="":
        params["with_genres"] = int(str(genre_id).strip())
    
    
    # Retrieve matching movies from TMDb
    data = tmdb_get("/discover/movie", params)
    
    if data is None:
        if include_pagination:
            return None, None
        return None 
    # results has the movie dictionaries returned by TMBD like id, title, release date, genre ids, etc.
    results = data.get("results",[])
    # Check whether TMDb returned a valid list of movies
    if not isinstance(results, list):
        if include_pagination:
            return None,None
        return None 
        
    total_pages_value = data.get("total_pages", 0)
    if (not isinstance(total_pages_value, int) or isinstance(total_pages_value, bool) or total_pages_value<0):
        if include_pagination:
            return None, None
        return None

    total_pages = min(total_pages_value, 500)
    
    genre_map = get_genre_map()
    movies = []
    
    for movie in results:
        if not isinstance(movie, dict):
            continue # Skip entries that are not movie dictionaries
        
        if (not isinstance(movie.get("id"), int) or isinstance(movie.get("id"), bool) or movie.get("id") <= 0):
            continue # Skip entries with invalid movie IDs
        
        
        # Get the movie title
        title = movie.get("title")
        # Check whether title is invalid or empty
        if (title is None or not isinstance(title, str) or title.strip() == ""):
            movie["title"] = "Unknown Title"

        # Get the release date
        release_date = movie.get("release_date")
        # Check whether release_date is a string
        if  not isinstance(release_date, str):
            movie["release_date"] = ""


        # Get the movie's rating
        vote_average = movie.get("vote_average")
        # Check whether the rating is valid
        if ( not isinstance(vote_average, (int, float)) or isinstance(vote_average, bool) or not (0 <= vote_average <= 10)):
            movie["vote_average"] = None

        
        if not isinstance(movie.get("genre_ids"),list):
            movie["genre_ids"] = []
            
            
        valid_genre_ids = []

        for current_genre_id in movie["genre_ids"]:
            if (isinstance(current_genre_id,int) and not isinstance(current_genre_id,bool) and current_genre_id>0):
                valid_genre_ids.append(current_genre_id)

        movie["genre_ids"] = valid_genre_ids

        # Check whether poster_path is a string or None
        if (movie.get("poster_path") is not None and not isinstance(movie.get("poster_path"), str)):
            movie["poster_path"] = None
            
        # Add the formatted movie to our list
        movies.append(format_movie(movie, genre_map))
    if include_pagination:
        return movies, total_pages
    return movies