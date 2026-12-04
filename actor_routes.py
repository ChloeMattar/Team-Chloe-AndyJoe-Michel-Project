from flask import Blueprint, render_template, abort
from actor_profiles import get_person_profile, get_person_filmography

actor_bp = Blueprint("actor", __name__)

@actor_bp.route("/person/<int:person_id>")
def person_profile(person_id):
    if person_id <= 0:
        abort(400)

    person = get_person_profile(person_id)

    if person is None:
        abort(503, description="Person profile could not be retrieved.")
    
    filmography = get_person_filmography(person_id)
    error = None
    if filmography is None: 
        filmography = []
        error = "Filmography could not be retrieved."
    return render_template("actor_profile.html", person=person, filmography=filmography, error=error)    