MatchIt
Find your next movie match.

MatchIt is a full-stack movie discovery and recommendation web application developed for the GIN446 Web Programming course at the Holy Spirit University of Kaslik (USEK). It helps users decide what to watch, explore movies, discover recommendations, save favorites and organize personalized movie marathons.

Movie information is retrieved from The Movie Database (TMDb) API.

Live website: MatchIt on Render
Team — Group 3
Student	Student ID
Chloe Mattar	202400007
Andy-Joe Haddad	202401127
Michel Hajjar	202400528


Course: GIN446 — Web Programming
Academic year: Fall 2026–2027
Features
Movie discovery
- Browse suggested and trending movies on the home page.
- Search for movies by title, actor or director.
- Discover movies by genre or mood: happy, emotional, romantic, scary, adventurous and mind-bending.
- Apply advanced filters by release year, minimum rating, language and genre.
- Explore movie details, posters, descriptions, ratings, runtime, release dates, age certifications, cast, directors, trailers, similar movies and available watch providers when supplied by TMDb.
- View actor and director profiles, biographies and filmographies.
Recommendations
- Find recommendations based on a selected movie.
- Combine multiple selected movies to discover recommendations.
- Receive recommendations based on group genre preferences.
- Discover movies based on saved favorites.
Pick for Me
- Random Movie Generator: discover a movie when unsure what to watch.
- Movie Battle: compare movies head-to-head and select an ultimate winner.
User accounts and favorites
- Register, log in and log out using session-based authentication.
- Save and remove favorite movies.
- Filter favorites by genre and minimum rating, and sort by title or rating.
Movie marathons
- Create personalized movie collections or generate a genre-based marathon.
- Add and remove movies from a marathon.
- Mark movies as watched or unwatched and track completion progress.
- Complete or delete marathons.
- Access personal favorites and marathons through the account menu.
Technologies
Component	Technology
Backend	Python, Flask
Frontend	HTML5, CSS3, JavaScript, Jinja2
External API	TMDb API v3, Requests
Database	SQLAlchemy, SQLite (local), PostgreSQL (Render)
Authentication	Flask sessions, Werkzeug password hashing
Configuration	python-dotenv
Production server	Gunicorn
Deployment and version control	Render, Git, GitHub


Getting started locally
Prerequisites
- Python 3 and pip
- Git (if cloning the repository)
- A TMDb API Read Access Token from TMDb
- Internet access for movie data
1. Clone the repository
git clone https://github.com/ChloeMattar/Team-Chloe-AndyJoe-Michel-Project.git
cd Team-Chloe-AndyJoe-Michel-Project
Alternatively, extract the submitted project archive and open its root directory in VS Code.
2. Create and activate a virtual environment
Windows (PowerShell):
python -m venv venv
.\venv\Scripts\Activate.ps1
macOS/Linux:
python3 -m venv venv
source venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
4. Configure environment variables
Create a .env file in the project root using .env.example as a template.
SECRET_KEY=replace-with-a-long-random-secret
TMDB_TOKEN=replace-with-your-tmdb-read-access-token
Generate a random secret if needed:
python -c "import secrets; print(secrets.token_hex(32))"
Variable	Purpose
SECRET_KEY	Signs Flask session cookies
TMDB_TOKEN	Authenticates requests to TMDb
DATABASE_URL	Optional PostgreSQL connection URL; leave unset for local SQLite


Never commit .env or publish actual credentials.
5. Run the application
flask --app app run --debug
Open http://127.0.0.1:5000 in your browser.

The application creates missing database tables at startup. A local app.db SQLite database is used when DATABASE_URL is not configured.
Project structure
MatchIt/
├── app.py                     # Main routes, authentication and account features
├── api_client.py              # TMDb API requests and movie data formatting
├── discovery.py               # Discovery and recommendation logic
├── discovery_routes.py        # Discovery and recommendation routes
├── discovery_validators.py    # Discovery input validation
├── advanced_filters.py        # Advanced movie filtering
├── actor_profiles.py          # Person profiles and filmography logic
├── actor_routes.py            # Actor and director profile routes
├── movie_battle.py            # Movie Battle logic
├── battle_routes.py           # Movie Battle routes
├── models.py                  # SQLAlchemy database models
├── validators.py              # Authentication and search validation
├── reset_db.py                # Development-only database reset
├── templates/                 # Jinja2 HTML templates
├── static/                    # Stylesheets, JavaScript and images
├── requirements.txt           # Python dependencies
├── .env.example               # Environment configuration template
├── Procfile                   # Production start command
└── README.md
Database design
The database stores user-specific information, while movie metadata is obtained from TMDb using movie IDs.
Table	Purpose
account	User ID, username, email and hashed password
favorite	Saved TMDb movie IDs linked to user accounts
marathon	Personalized movie collections linked to user accounts
marathon_movie	Movies belonging to a marathon, including watched status


Relationships:
- One account can have many favorites and marathons.
- One marathon can contain many marathon movie entries.
- Unique constraints prevent duplicate favorites for a user and duplicate movies within a marathon.
Warning: reset_db.py drops and recreates tables. Only use it intentionally against a disposable development database. Do not run it against the deployed database containing user accounts, favorites or marathons.
Deployment on Render
The application is deployed as a Python web service connected to a PostgreSQL database.
Setting	Value
Build command	pip install -r requirements.txt
Start command	gunicorn app:app
Environment variables	SECRET_KEY, TMDB_TOKEN, DATABASE_URL


The production database connection is supplied through DATABASE_URL. The application creates missing tables on startup; schema changes to existing tables may require a migration.
Demonstration
The deployed application can be explored without an account for public movie discovery and recommendations. Create an account or use the separately provided demonstration credentials to explore personal favorites and marathons.

Acknowledgments
- GIN446 Web Programming course, Holy Spirit University of Kaslik (USEK), for the Flask project starter and course material.
- The Movie Database (TMDb) for movie data, images and API services.
This product uses the TMDb API but is not endorsed or certified by TMDb.

Developed for educational purposes.