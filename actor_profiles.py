from api_client import tmdb_get, IMAGE_BASE_URL
def get_person_profile(person_id):
    if not isinstance(person_id, int): 
        return None
    if isinstance(person_id, bool): 
        return None
    if person_id <= 0 : 
        return None
    data = tmdb_get(f"/person/{person_id}")
    if data is None: 
        return None
    profile_path = data.get("profile_path")
    
    image = IMAGE_BASE_URL + profile_path if profile_path else None
    return {
        "id": data.get("id"),
        "name": data.get("name"),
        "image": image,
        "biography": data.get("biography") or ""
    }

def get_person_filmography(person_id):
    if not isinstance(person_id, int):
        return None

    if isinstance(person_id, bool):
        return None

    if person_id <= 0:
        return None

    data = tmdb_get(f"/person/{person_id}/movie_credits")

    if data is None:
        return None

    cast = data.get("cast", [])
    crew = data.get("crew", [])

    directors = [movie for movie in crew if movie.get("job") == "Director"]

    combined_movies = cast + directors

    seen_ids = set()
    filmography = []

    for movie in combined_movies:
        movie_id = movie["id"]

        if movie_id in seen_ids:
            continue

        seen_ids.add(movie_id)

        poster_path = movie.get("poster_path")
        image = IMAGE_BASE_URL + poster_path if poster_path else None

        filmography.append({
            "id": movie_id,
            "title": movie.get("title"),
            "image": image,
            "release_date": movie.get("release_date"),
            "vote_average": movie.get("vote_average")
        })

    return filmography


    