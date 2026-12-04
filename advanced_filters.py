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

def validate_keyword(keyword):
    if keyword is None:
        return True

    if not isinstance(keyword, str):
        return False

    keyword = keyword.strip()

    if keyword == "":
        return True

    if len(keyword) > 100:
        return False

    if not keyword.isprintable():
        return False

    if not any(char.isalnum() for char in keyword):
        return False

    return True
def get_keyword_id(keyword):
    if not validate_keyword(keyword):
        raise ValueError("Invalid keyword")

    if keyword is None or keyword.strip() == "":
        return None

    keyword = keyword.strip()

    data = tmdb_get("/search/keyword", {"query": keyword})

    if data is None:
        return None

    results = data.get("results", [])

    if not isinstance(results, list):
        return None

    for result in results:
        if not isinstance(result, dict):
            continue

        keyword_id = result.get("id")
        keyword_name = result.get("name")

        if type(keyword_id) is not int or keyword_id <= 0:
            continue

        if not isinstance(keyword_name, str):
            continue

        if keyword_name.strip().casefold() == keyword.casefold():
            return keyword_id

    return 0

def validate_provider_id(provider_id):
    if provider_id is None or str(provider_id).strip() == "":
        return True

    provider_text = str(provider_id).strip()

    if not provider_text.isascii() or not provider_text.isdigit():
        return False

    try:
        return int(provider_text) > 0
    except ValueError:
        return False

def get_available_providers(region="LB"):
    data = tmdb_get(
        "/watch/providers/movie",
        {"watch_region": region}
    )

    if data is None:
        return None

    results = data.get("results", [])

    if not isinstance(results, list):
        return None

    providers = []
    seen_ids = set()

    for provider in results:
        if not isinstance(provider, dict):
            continue

        provider_id = provider.get("provider_id")
        provider_name = provider.get("provider_name")

        if type(provider_id) is not int or provider_id <= 0:
            continue

        if not isinstance(provider_name, str) or not provider_name.strip():
            continue

        if provider_id in seen_ids:
            continue

        seen_ids.add(provider_id)

        providers.append({
            "id": provider_id,
            "name": provider_name
        })

    return sorted(providers, key=lambda provider: provider["name"].casefold())

def get_available_certifications(region="LB"):
    data = tmdb_get("/certification/movie/list")

    if data is None:
        return None

    certifications = data.get("certifications", {})

    if not isinstance(certifications, dict):
        return None

    region_certifications = certifications.get(region, [])

    if not isinstance(region_certifications, list):
        return None

    valid_certifications = []
    seen = set()

    for item in region_certifications:
        if not isinstance(item, dict):
            continue

        certification = item.get("certification")

        if not isinstance(certification, str) or not certification.strip():
            continue

        certification = certification.strip()

        if certification in seen:
            continue

        seen.add(certification)
        valid_certifications.append(certification)

    return valid_certifications

def validate_certification(certification):
    if certification is None:
        return True

    if not isinstance(certification, str):
        return False

    certification = certification.strip()

    if certification == "":
        return True

    if len(certification) > 20:
        return False

    if not certification.isprintable():
        return False

    if not any(char.isalnum() for char in certification):
        return False

    return True

def get_filtered_movies(year=None, page=1, min_rating=None, language=None, genre_id=None, include_pagination=False, keyword=None, provider_id=None, certification=None):

    if not validate_release_year(year):
        raise ValueError("Invalid release year")
    
    if not validate_min_rating(min_rating):
        raise ValueError("Invalid minimum rating")
    
    if not validate_original_language(language):
        raise ValueError("Invalid original language")
    
    if not validate_optional_genre_id(genre_id):
        raise ValueError("Invalid genre id")
    
    if not validate_keyword(keyword):
        raise ValueError("Invalid keyword")
    
    if not validate_provider_id(provider_id):
        raise ValueError("Invalid provider id")

    if not validate_certification(certification):
        raise ValueError("Invalid age certification")
     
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
    if keyword is not None and keyword.strip() != "":
        keyword_id = get_keyword_id(keyword)

        # Handle API failure
        if keyword_id is None:
            if include_pagination:
                return None, None
            return None

        # Handle keyword not found
        if keyword_id == 0:
            if include_pagination:
                return [], 0
            return []

        params["with_keywords"] = keyword_id
    
    if provider_id is not None and str(provider_id).strip() != "":
        provider_id = int(str(provider_id).strip())

        providers = get_available_providers("LB")

        # Handle API failure
        if providers is None:
            if include_pagination:
                return None, None
            return None

        # Check whether the provider is available in Lebanon
        valid_provider_ids = {
            provider["id"] for provider in providers
        }

        if provider_id not in valid_provider_ids:
            raise ValueError("Invalid or unavailable streaming provider")

        params["with_watch_providers"] = provider_id
        params["watch_region"] = "LB"
    
    # Age certification filter
    if certification is not None and certification.strip() != "":
        certification = certification.strip().upper()

        certifications = get_available_certifications("US")

        # Handle API failure
        if certifications is None:
            if include_pagination:
                return None, None
            return None

        # Handle unsupported regional certifications
        if not certifications:
            raise ValueError("Age certifications are unavailable")

        # Validate the selected certification
        if certification not in certifications:
            raise ValueError("Invalid or unsupported age certification")

        params["certification_country"] = "US"
        params["certification"] = certification
        params["region"] = "US"
    
    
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