from flask import Blueprint, request, render_template, redirect, url_for, session, flash
import secrets
from movie_battle import create_battle, get_battle_winner, get_current_match, get_battle_movie, select_movie

battle_bp = Blueprint("battle", __name__)
def validate_csrf_token():
    # Retrieve both CSRF tokens
    submitted_token = request.form.get("csrf_token")
    session_token = session.get("battle_csrf_token")

    # Ensure both tokens are strings
    if not isinstance(submitted_token, str) or not isinstance(session_token, str):
        return False

    # Ensure neither token is empty
    if not submitted_token or not session_token:
        return False

    # Securely compare both tokens
    return secrets.compare_digest(
        submitted_token.encode("utf-8"),
        session_token.encode("utf-8")
    )

# Start a new Movie Battle
@battle_bp.route("/movie-battle/start", methods=["POST"])
def start_battle():
     # Validate the CSRF token before starting a battle
    if not validate_csrf_token():
        flash("Invalid security token. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))
    battle = create_battle()

    # Handle TMDb API failure
    if battle is None:
        flash("Unable to retrieve movies. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))

    # Handle insufficient movie candidates
    if not isinstance(battle, dict) or not battle:
        flash("Not enough movies to start a battle.", "error")
        return redirect(url_for("battle.movie_battle"))

    # Store the battle in the session
    session["movie_battle"] = battle

    return redirect(url_for("battle.movie_battle"))


# Display the Movie Battle page
@battle_bp.route("/movie-battle", methods=["GET"])
def movie_battle():
    if "battle_csrf_token" not in session:
        session["battle_csrf_token"] = secrets.token_hex(32)  # Generate a new CSRF token if not present
    # Retrieve the current battle from the session
    battle = session.get("movie_battle")

    # If no battle exists, display the starting page
    if not isinstance(battle, dict) or not battle:
        return render_template("movie_battle.html", battle=None)

    # Check if the battle has been completed
    if battle.get("completed") is True:
        winner = get_battle_winner(battle)

        # Handle failure to retrieve the winning movie
        if winner is None:
            flash("Unable to retrieve the winning movie. Please try again.", "error")

        return render_template("movie_battle.html", battle=battle, winner=winner)


    # Retrieve the current comparison
    current_match = get_current_match(battle)
    if current_match is None:
        flash("Invalid battle state. Please restart the battle.", "error")
        return render_template("movie_battle.html", battle=battle, battle_error=True)
    
    # Extract the two competing movie IDs
    movie1_id, movie2_id = current_match
    
    # Retrieve information about both movies
    movie1 = get_battle_movie(movie1_id)
    movie2 = get_battle_movie(movie2_id)
    
    
    if movie1 is None or movie2 is None:
        flash("Unable to retrieve the competing movies. Please try again.", "error")
        return render_template("movie_battle.html", battle=battle, battle_error=True)
    
        # Display the existing battle
    return render_template("movie_battle.html", battle=battle, movie1=movie1, movie2=movie2)

# Handle the user's movie selection
@battle_bp.route("/movie-battle/select", methods=["POST"])
def select_battle_movie():
    # Validate the CSRF token before processing the selection
    if not validate_csrf_token():
        flash("Invalid security token. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))
    # Retrieve the current battle from the session
    battle = session.get("movie_battle")

    # Check if a valid battle exists
    if not isinstance(battle, dict) or not battle:
        flash("No active battle. Please start a new battle.", "error")
        return redirect(url_for("battle.movie_battle"))
    
    # Retrieve the selected movie ID from the form
    selected_movie_id = request.form.get("movie_id", type=int)

    # Validate the selected movie ID
    if type(selected_movie_id) is not int or selected_movie_id <= 0:
        flash("Invalid movie selection. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))
    
    # Retrieve the battle ID from the submitted form
    submitted_battle_id = request.form.get("battle_id")
    current_battle_id = battle.get("battle_id")

    # Validate the submitted battle ID
    if type(submitted_battle_id) is not str or not submitted_battle_id or submitted_battle_id != current_battle_id:
        flash("Invalid or outdated battle. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))
    
    # Retrieve the submitted and current round numbers
    submitted_round = request.form.get("round", type=int)
    current_round = battle.get("next_index")

    # Validate the submitted round number
    if type(submitted_round) is not int or submitted_round < 1 or submitted_round != current_round:
        flash("Invalid or outdated round. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))
    
    # Process the user's movie selection
    updated_battle = select_movie(battle, selected_movie_id)
    if updated_battle is None:
        flash("Unable to process your selection. Please try again.", "error")
        return redirect(url_for("battle.movie_battle"))
    
    # Save the updated battle in the session
    session["movie_battle"] = updated_battle

    # Redirect to the next round or display the final winner
    return redirect(url_for("battle.movie_battle"))