from flask import Blueprint, request,render_template, redirect, url_for, flash
from discovery_validators import validate_genre_id, validate_mood, validate_person_name, validate_movie_id,validate_page
from api_client import get_genre_map
from discovery import discover_by_genre, discover_by_mood, search_actor as api_search_actor, search_director as api_search_director, get_random_movie, get_recommendations
from validators import validate_search
from advanced_filters import (get_filtered_movies,get_available_providers, get_available_certifications)
from flask import session
from discovery_validators import validate_movie_selection 
from discovery import get_multiple_recommendations
from discovery import get_group_recommendations
from discovery_validators import validate_group_preferences
import api_client

discovery_bp = Blueprint("discovery", __name__)

@discovery_bp.route("/discover/genre")
def discover_genre():
    genre_id = request.args.get("genre_id")
    page = request.args.get("page", "1")
    if (not validate_genre_id(genre_id)):
        return f"Invalid Genre ID", 400
    elif (not validate_page(page)):
        return f"Invalid Page", 400
    else: 
        # Retrieve the available TMDb genres
        genre_map = get_genre_map()
        # Handle failure to retrieve the available genres
        if not genre_map:
            error = "Unable to retrieve genres. Please try again later."
            return render_template(
                "discovery_results.html",
                movies=[],
                error=error
            ), 503
        # Check whether the genre ID exists
        if int(genre_id) not in genre_map:
            return "Invalid Genre ID", 400
        # Retrieve movies and pagination information
        movies, total_pages = discover_by_genre(genre_id, int(page), include_pagination=True)
        error = None
        # Handle TMDb API request failure
        if total_pages is None:
            error = "Unable to retrieve movies. Please try again later."
        # Pass the results, pagination and error message to the template
        return render_template("discovery_results.html", movies=movies, page=int(page), genre_id=genre_id,genre_name=genre_map[int(genre_id)], total_pages=total_pages, error=error)

@discovery_bp.route("/discover/mood")
def discover_mood():
    mood = request.args.get("mood")
    page = request.args.get("page", "1")
    if (not validate_mood(mood)):
        return f"Invalid Mood", 400
    elif (not validate_page(page)):
        return f"Invalid Page", 400
    else:
        # Retrieve mood movies and pagination information
        movies, total_pages = discover_by_mood(mood, int(page), include_pagination=True)
        error = None
        # Handle complete or partial API request failures
        if total_pages is None:
            if movies:
                error = "Some movies could not be retrieved. Please try again later."
            else:
                error = "Unable to retrieve movies. Please try again later."
        # Pass the results, pagination and error message to the template
        return render_template("discovery_results.html", movies=movies, page=int(page), mood=mood, total_pages=total_pages, error=error)


@discovery_bp.route("/discover/advanced")
def discover_advanced():
    year = request.args.get("year")
    min_rating = request.args.get("min_rating")
    language = request.args.get("language")
    genre_id = request.args.get("genre_id")
    keyword = request.args.get("keyword")
    provider_id = request.args.get("provider_id")
    certification = request.args.get("certification")
    page = request.args.get("page", "1")

    if not validate_page(page):
        return "Invalid Page", 400

    try:
        movies, total_pages = get_filtered_movies(
            year=year,
            min_rating=min_rating,
            language=language,
            genre_id=genre_id,
            keyword=keyword,
            provider_id=provider_id,
            certification=certification,
            page=page,
            include_pagination=True
        )

    except ValueError as e:
        return render_template(
            "discovery_results.html",
            movies=[],
            search_type="advanced",
            error=str(e)
        ), 400

    error = None

    if total_pages is None:
        error = "Unable to retrieve movies. Please try again later."
        movies = []

    return render_template(
        "discovery_results.html",
        movies=movies,
        page=int(page),
        total_pages=total_pages,
        search_type="advanced",
        year=year,
        min_rating=min_rating,
        language=language,
        genre_id=genre_id,
        keyword=keyword,
        provider_id=provider_id,
        certification=certification,
        error=error
    )

@discovery_bp.route("/search/actor")

def search_actor():
    name = request.args.get("name")
    page = request.args.get("page", "1")
    if (not validate_person_name(name)):
        return f"Invalid Name", 400
    elif (not validate_page(page)):
        return f"Invalid Page", 400
    else:
        # Retrieve actor movies and pagination information
        movies, total_pages = api_search_actor(name, int(page), include_pagination=True)
        error = None
        # Handle complete or partial API request failures
        if total_pages is None:
            if movies:
                error = "Some movies could not be retrieved. Please try again later."
            else:
                error = "Unable to retrieve movies. Please try again later."
        # Pass the results, pagination and error message to the template
        return render_template("discovery_results.html", movies=movies, page=int(page), total_pages=total_pages, search_type="actor", query=name, error=error)

@discovery_bp.route("/search/director")
def search_director():
    name = request.args.get("name")
    page = request.args.get("page", "1")
    if (not validate_person_name(name)):
        return f"Invalid Name", 400
    elif (not validate_page(page)):
        return f"Invalid Page", 400
    else:
        # Retrieve director movies and pagination information
        movies, total_pages = api_search_director(name, int(page), include_pagination=True)
        error = None
        # Handle complete or partial API request failures
        if total_pages is None:
            if movies:
                error = "Some movies could not be retrieved. Please try again later."
            else:
                error = "Unable to retrieve movies. Please try again later."
        # Pass the results, pagination and error message to the template
        return render_template("discovery_results.html", movies=movies, page=int(page), total_pages=total_pages, search_type="director", query=name, error=error)


@discovery_bp.route("/random")
def random_movie (): 
    movie = get_random_movie ()
    if movie is None:
        error = "Unable to select a random movie. Please try again later."
        return render_template("pick_movie.html", error=error), 503
    else:
        # Redirect to the selected movie's details page
        return redirect(url_for("item", item_id=movie["id"], from_random=1))

@discovery_bp.route("/recommendations/<movie_id>")
def get_movie_recommendations(movie_id):
    if not validate_movie_id(movie_id):
        return "Invalid Movie ID", 400
    else:
        movies = get_recommendations(movie_id, include_error=True)
        error = None
        # Handle API request failures
        if movies is None:
            error = "Unable to retrieve recommendations. Please try again later."
            movies = []
        # Pass recommendations and error message to the template
        return render_template("discovery_results.html", movies=movies, search_type="recommendations", error=error)

@discovery_bp.route("/recommendations")
def recommendations_page():
    return render_template("recommendations.html")

@discovery_bp.route("/discover")
def discover_page():
    genres = get_genre_map()

    providers = get_available_providers("LB")
    certifications = get_available_certifications("US")

    return render_template(
        "discover.html",
        genres=genres,
        providers=providers or [],
        certifications=certifications or [],
        providers_error=providers is None,
        certifications_error=certifications is None
    )

@discovery_bp.route("/pick-movie")
def pick_movie():
    return render_template("pick_movie.html")

@discovery_bp.route("/recommendations/select")
def select_recommendation_movie():
    query = request.args.get("q", "").strip()
    movies = []
    error = None
    if "q" in request.args:
        error = validate_search(query)
        # Search for movies only if the query is valid
        if error is None:
            movies = api_client.search(query, include_error=True)
            # Handle API request failures
            if movies is None:
                error = "Unable to search for movies. Please try again later."
                movies = []
    return render_template("select_movie.html", movies=movies, query=query, error=error)


@discovery_bp.route("/recommendations/multiple")
def select_multiple_movies():
    query = request.args.get("q", "").strip()
    movies = []
    error = None
    selected_movies = session.get("selected_movies", [])

    if "q" in request.args:
        error = validate_search(query)

        if error is None:
            movies = api_client.search(query, include_error=True)

            if movies is None:
                error = "Unable to search for movies. Please try again later."
                movies = []
    selected_movie_details = []

    for movie_id in selected_movies:
        movie = api_client.get_item(movie_id)
        if movie:
            selected_movie_details.append(movie)
    return render_template(
        "select_multiple_movies.html",
        movies=movies,
        query=query,
        error=error,
        selected_movies=selected_movies,
        selected_movie_details=selected_movie_details
    )

@discovery_bp.route("/recommendations/multiple/add", methods=["POST"])
def add_selected_movie():
    movie_id = request.form.get("movie_id")
    query = request.form.get("query")

    if not validate_movie_id(movie_id):
        return "Invalid Movie ID", 400

    movie_id = int(movie_id)

    selected_movies = session.get("selected_movies", [])

    if movie_id not in selected_movies and len(selected_movies) < 5:
        selected_movies.append(movie_id)
        session["selected_movies"] = selected_movies

    if query:
        return redirect(url_for("discovery.select_multiple_movies", q=query))
    else: 
        return redirect(url_for("discovery.select_multiple_movies"))


@discovery_bp.route("/recommendations/multiple/remove", methods=["POST"])
def remove_selected_movie():
    movie_id = request.form.get("movie_id")
    query = request.form.get("query")
    if not validate_movie_id(movie_id):
        return "Invalid Movie ID", 400
    movie_id = int(movie_id)

    selected_movies = session.get("selected_movies", [])

    if movie_id in selected_movies: 
        selected_movies.remove(movie_id)        
        session["selected_movies"] = selected_movies
    if query:
        return redirect(url_for("discovery.select_multiple_movies", q=query))
    else: 
        return redirect(url_for("discovery.select_multiple_movies"))

@discovery_bp.route("/recommendations/multiple/results", methods=["POST"])
def get_multiple_movie_recommendations():
    movie_ids = session.get("selected_movies", [])

    if not validate_movie_selection(movie_ids):
        return redirect(url_for("discovery.select_multiple_movies"))
    movies = get_multiple_recommendations(movie_ids)
    error = None
    if movies is None: 
        error = "Unable to retrieve recommendations. Please try again later."
        movies = []
    return render_template("discovery_results.html", movies=movies, error=error, search_type="multiple_recommendations")

@discovery_bp.route("/recommendations/group", methods=["GET", "POST"])
def group_recommendations():
    genres = api_client.get_genre_map()

    if request.method == "GET":
        return render_template(
            "group_recommendations.html",
            genres=genres
        )
    group_preferences = []

    try:
        for i in range(1, 6):
            preferences = request.form.getlist(f"person_{i}")

            if preferences or i <= 2:
                group_preferences.append(
                    [int(genre_id) for genre_id in preferences]
                )

    except (ValueError, TypeError):
        flash("Invalid genre preferences.")
        return redirect(url_for("discovery.group_recommendations"))
    if not validate_group_preferences(group_preferences):
        flash("Please provide valid preferences for 2 to 5 participants, with 1 to 3 genres each.")
        return redirect(url_for("discovery.group_recommendations"))

    movies = get_group_recommendations(group_preferences)
    error = None
    if movies is None:
        error = "Unable to generate group recommendations. Please try again."
        movies = []
    return render_template(
        "discovery_results.html",
        movies=movies,
        error=error,
        search_type="group_recommendations",
        participant_count=len(group_preferences)
    )
