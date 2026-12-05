import api_client
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from api_client import search
from validators import validate_search
from discovery_validators import validate_movie_id


wheel_bp = Blueprint("wheel", __name__)

@wheel_bp.route("/movie-wheel")
def movie_wheel():
    wheel_movies = session.get("wheel_movies", [])
    selected_movie_details = []

    for movie_id in wheel_movies:
        movie = api_client.get_item(movie_id)

        if movie:
            selected_movie_details.append(movie)

    return render_template(
        "movie_wheel.html",
        selected_movie_details=selected_movie_details,
        movies=[],
        query="",
        error=None
    )

@wheel_bp.route("/movie-wheel/search")
def search_movie_for_wheel():
    query = request.args.get("q", "").strip()
    error = validate_search(query)
    movies = []

    if error is None:
        movies = api_client.search(query, include_error=True)

        if movies is None:
            error = "Unable to search for movies. Please try again later."
            movies = []

    # Load movies already selected for the wheel
    wheel_movies = session.get("wheel_movies", [])
    selected_movie_details = []

    for movie_id in wheel_movies:
        movie = api_client.get_item(movie_id)

        if movie:
            selected_movie_details.append(movie)

    return render_template(
        "movie_wheel.html",
        selected_movie_details=selected_movie_details,
        movies=movies,
        query=query,
        error=error
    )


@wheel_bp.route("/movie-wheel/add", methods=["POST"])
def add_wheel_movie():
    query = request.form.get("query", "")
    movie_id = request.form.get("movie_id")

    if not validate_movie_id(movie_id):
        return "Invalid Movie ID", 400

    movie_id = int(movie_id)
    wheel_movies = session.get("wheel_movies", [])

    if movie_id in wheel_movies:
        flash("This movie is already on your wheel!", "warning")

    elif len(wheel_movies) >= 10:
        flash("Your wheel can contain a maximum of 10 movies!", "warning")

    else:
        wheel_movies.append(movie_id)
        session["wheel_movies"] = wheel_movies
        flash("Movie added successfully!", "success")

    return redirect(url_for("wheel.search_movie_for_wheel", q=query))


@wheel_bp.route("/movie-wheel/remove/<int:movie_id>", methods=["POST"])
def remove_wheel_movie(movie_id):
    wheel_movies = session.get("wheel_movies", [])

    if movie_id in wheel_movies:
        wheel_movies.remove(movie_id)
        session["wheel_movies"] = wheel_movies

    return redirect(url_for("wheel.movie_wheel"))


@wheel_bp.route("/movie-wheel/clear", methods=["POST"])
def clear_wheel():
    session["wheel_movies"] = []
    return redirect(url_for("wheel.movie_wheel"))


@wheel_bp.route("/movie-wheel/remove-winner", methods=["POST"])
def remove_winner():
    data = request.get_json()
    movie_id = data.get("movie_id")

    # Convert the ID to a string for validation
    if not validate_movie_id(str(movie_id)):
        return jsonify({"success": False}), 400

    movie_id = int(movie_id)
    wheel_movies = session.get("wheel_movies", [])

    if movie_id in wheel_movies:
        wheel_movies.remove(movie_id)
        session["wheel_movies"] = wheel_movies

        return jsonify({"success": True})

    return jsonify({"success": False, "error": "Movie not found"}), 404


