
import unittest
from unittest.mock import patch
from flask import Flask

from actor_profiles import get_person_profile, get_person_filmography
from actor_routes import actor_bp
from api_client import get_director_profiles, IMAGE_BASE_URL


# ========================================
# 1. PERSON PROFILE TESTS
# ========================================

class TestPersonProfile(unittest.TestCase):

    @patch("actor_profiles.tmdb_get")
    def test_valid_person(self, mock_get):
        mock_get.return_value = {
            "id": 525,
            "name": "Christopher Nolan",
            "profile_path": "/nolan.jpg",
            "biography": "British and American filmmaker."
        }

        result = get_person_profile(525)

        self.assertEqual(result["id"], 525)
        self.assertEqual(result["name"], "Christopher Nolan")
        self.assertEqual(result["image"], IMAGE_BASE_URL + "/nolan.jpg")
        self.assertEqual(
            result["biography"],
            "British and American filmmaker."
        )

        mock_get.assert_called_once_with("/person/525")

    @patch("actor_profiles.tmdb_get")
    def test_missing_profile_picture(self, mock_get):
        mock_get.return_value = {
            "id": 525,
            "name": "Christopher Nolan",
            "profile_path": None,
            "biography": "Biography"
        }

        result = get_person_profile(525)

        self.assertIsNone(result["image"])

    @patch("actor_profiles.tmdb_get")
    def test_missing_biography(self, mock_get):
        mock_get.return_value = {
            "id": 525,
            "name": "Christopher Nolan",
            "biography": None
        }

        result = get_person_profile(525)

        self.assertEqual(result["biography"], "")

    @patch("actor_profiles.tmdb_get")
    def test_api_failure(self, mock_get):
        mock_get.return_value = None

        self.assertIsNone(get_person_profile(525))

    @patch("actor_profiles.tmdb_get")
    def test_invalid_id(self, mock_get):
        self.assertIsNone(get_person_profile("525"))
        mock_get.assert_not_called()

    @patch("actor_profiles.tmdb_get")
    def test_non_positive_id(self, mock_get):
        self.assertIsNone(get_person_profile(0))
        self.assertIsNone(get_person_profile(-10))
        mock_get.assert_not_called()

    @patch("actor_profiles.tmdb_get")
    def test_boolean_id(self, mock_get):
        self.assertIsNone(get_person_profile(True))
        self.assertIsNone(get_person_profile(False))
        mock_get.assert_not_called()


# ========================================
# 2. FILMOGRAPHY TESTS
# ========================================

class TestPersonFilmography(unittest.TestCase):

    @patch("actor_profiles.tmdb_get")
    def test_actor_filmography(self, mock_get):
        mock_get.return_value = {
            "cast": [
                {
                    "id": 1,
                    "title": "Movie A",
                    "poster_path": "/movie.jpg",
                    "release_date": "2025-01-01",
                    "vote_average": 8.5
                }
            ],
            "crew": []
        }

        result = get_person_filmography(100)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], 1)
        self.assertEqual(result[0]["title"], "Movie A")
        self.assertEqual(result[0]["image"], IMAGE_BASE_URL + "/movie.jpg")
        self.assertEqual(result[0]["release_date"], "2025-01-01")
        self.assertEqual(result[0]["vote_average"], 8.5)

        mock_get.assert_called_once_with("/person/100/movie_credits")

    @patch("actor_profiles.tmdb_get")
    def test_director_filmography(self, mock_get):
        mock_get.return_value = {
            "cast": [],
            "crew": [
                {
                    "id": 157336,
                    "title": "Interstellar",
                    "job": "Director"
                }
            ]
        }

        result = get_person_filmography(525)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["title"], "Interstellar")

    @patch("actor_profiles.tmdb_get")
    def test_non_director_crew_ignored(self, mock_get):
        mock_get.return_value = {
            "cast": [],
            "crew": [
                {
                    "id": 1,
                    "title": "Movie A",
                    "job": "Producer"
                },
                {
                    "id": 2,
                    "title": "Movie B",
                    "job": "Director"
                }
            ]
        }

        result = get_person_filmography(100)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], 2)

    @patch("actor_profiles.tmdb_get")
    def test_duplicate_movies(self, mock_get):
        mock_get.return_value = {
            "cast": [
                {"id": 1, "title": "Movie A"},
                {"id": 1, "title": "Movie A"}
            ],
            "crew": [
                {
                    "id": 1,
                    "title": "Movie A",
                    "job": "Director"
                }
            ]
        }

        result = get_person_filmography(100)

        self.assertEqual(len(result), 1)

    @patch("actor_profiles.tmdb_get")
    def test_combined_filmography(self, mock_get):
        mock_get.return_value = {
            "cast": [
                {"id": 1, "title": "Movie A"}
            ],
            "crew": [
                {
                    "id": 2,
                    "title": "Movie B",
                    "job": "Director"
                }
            ]
        }

        result = get_person_filmography(100)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["id"], 1)
        self.assertEqual(result[1]["id"], 2)

    @patch("actor_profiles.tmdb_get")
    def test_empty_filmography(self, mock_get):
        mock_get.return_value = {
            "cast": [],
            "crew": []
        }

        self.assertEqual(get_person_filmography(100), [])

    @patch("actor_profiles.tmdb_get")
    def test_missing_movie_information(self, mock_get):
        mock_get.return_value = {
            "cast": [
                {
                    "id": 1,
                    "title": "Movie A"
                }
            ],
            "crew": []
        }

        result = get_person_filmography(100)

        self.assertIsNone(result[0]["image"])
        self.assertIsNone(result[0]["release_date"])
        self.assertIsNone(result[0]["vote_average"])

    @patch("actor_profiles.tmdb_get")
    def test_filmography_api_failure(self, mock_get):
        mock_get.return_value = None

        self.assertIsNone(get_person_filmography(100))

    @patch("actor_profiles.tmdb_get")
    def test_invalid_person_ids(self, mock_get):
        for person_id in [0, -1, "100", True, False, None]:
            with self.subTest(person_id=person_id):
                self.assertIsNone(
                    get_person_filmography(person_id)
                )

        mock_get.assert_not_called()


# ========================================
# 3. PERSON PROFILE ROUTE TESTS
# ========================================

class TestPersonProfileRoute(unittest.TestCase):

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["TESTING"] = True
        self.app.register_blueprint(actor_bp)
        self.client = self.app.test_client()

        self.person = {
            "id": 525,
            "name": "Christopher Nolan",
            "image": None,
            "biography": "Test biography"
        }

    @patch("actor_routes.render_template")
    @patch("actor_routes.get_person_filmography")
    @patch("actor_routes.get_person_profile")
    def test_valid_profile(self, mock_profile,
                           mock_filmography, mock_render):

        mock_profile.return_value = self.person
        mock_filmography.return_value = [
            {"id": 1, "title": "Movie A"}
        ]
        mock_render.return_value = "Person profile"

        response = self.client.get("/person/525")

        self.assertEqual(response.status_code, 200)

        mock_profile.assert_called_once_with(525)
        mock_filmography.assert_called_once_with(525)

        self.assertEqual(
            mock_render.call_args[0][0],
            "actor_profile.html"
        )

        self.assertEqual(
            mock_render.call_args.kwargs["person"],
            self.person
        )

    def test_invalid_zero_id(self):
        response = self.client.get("/person/0")

        self.assertEqual(response.status_code, 400)

    def test_invalid_string_id(self):
        response = self.client.get("/person/invalid")

        self.assertEqual(response.status_code, 404)

    @patch("actor_routes.get_person_profile")
    def test_profile_api_failure(self, mock_profile):
        mock_profile.return_value = None

        response = self.client.get("/person/525")

        self.assertEqual(response.status_code, 503)

    @patch("actor_routes.render_template")
    @patch("actor_routes.get_person_filmography")
    @patch("actor_routes.get_person_profile")
    def test_filmography_api_failure(self, mock_profile,
                                    mock_filmography, mock_render):

        mock_profile.return_value = self.person
        mock_filmography.return_value = None
        mock_render.return_value = "Person profile"

        response = self.client.get("/person/525")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            mock_render.call_args.kwargs["filmography"],
            []
        )

        self.assertTrue(
            mock_render.call_args.kwargs["error"]
        )

    @patch("actor_routes.render_template")
    @patch("actor_routes.get_person_filmography")
    @patch("actor_routes.get_person_profile")
    def test_public_access(self, mock_profile,
                           mock_filmography, mock_render):

        mock_profile.return_value = self.person
        mock_filmography.return_value = []
        mock_render.return_value = "Public profile"

        response = self.client.get("/person/525")

        self.assertEqual(response.status_code, 200)


# ========================================
# 4. DIRECTOR PROFILE TESTS
# ========================================

class TestDirectorProfiles(unittest.TestCase):

    def test_valid_director(self):
        credits = {
            "crew": [
                {
                    "id": 525,
                    "name": "Christopher Nolan",
                    "job": "Director"
                }
            ]
        }

        self.assertEqual(
            get_director_profiles(credits),
            [{"id": 525, "name": "Christopher Nolan"}]
        )

    def test_multiple_directors(self):
        credits = {
            "crew": [
                {"id": 1, "name": "Director A", "job": "Director"},
                {"id": 2, "name": "Director B", "job": "Director"}
            ]
        }

        result = get_director_profiles(credits)

        self.assertEqual(result, [
            {"id": 1, "name": "Director A"},
            {"id": 2, "name": "Director B"}
        ])

    def test_non_directors_ignored(self):
        credits = {
            "crew": [
                {"id": 1, "name": "Person A", "job": "Producer"},
                {"id": 2, "name": "Person B", "job": "Director"},
                {"id": 3, "name": "Person C", "job": "Writer"}
            ]
        }

        self.assertEqual(
            get_director_profiles(credits),
            [{"id": 2, "name": "Person B"}]
        )

    def test_duplicate_director_ids(self):
        credits = {
            "crew": [
                {"id": 525, "name": "Christopher Nolan", "job": "Director"},
                {"id": 525, "name": "Christopher Nolan", "job": "Director"}
            ]
        }

        self.assertEqual(
            len(get_director_profiles(credits)),
            1
        )

    def test_same_name_different_ids(self):
        credits = {
            "crew": [
                {"id": 1, "name": "Director A", "job": "Director"},
                {"id": 2, "name": "Director A", "job": "Director"}
            ]
        }

        self.assertEqual(
            len(get_director_profiles(credits)),
            2
        )

    def test_invalid_director_ids(self):
        for invalid_id in [None, 0, -1, "525", True, False, 1.5]:
            with self.subTest(person_id=invalid_id):
                credits = {
                    "crew": [
                        {
                            "id": invalid_id,
                            "name": "Director A",
                            "job": "Director"
                        }
                    ]
                }

                self.assertEqual(
                    get_director_profiles(credits),
                    []
                )

    def test_invalid_director_names(self):
        for invalid_name in [None, "", "   ", 123]:
            with self.subTest(name=invalid_name):
                credits = {
                    "crew": [
                        {
                            "id": 1,
                            "name": invalid_name,
                            "job": "Director"
                        }
                    ]
                }

                self.assertEqual(
                    get_director_profiles(credits),
                    []
                )

    def test_name_whitespace_removed(self):
        credits = {
            "crew": [
                {
                    "id": 525,
                    "name": "  Christopher Nolan  ",
                    "job": "Director"
                }
            ]
        }

        self.assertEqual(
            get_director_profiles(credits),
            [{"id": 525, "name": "Christopher Nolan"}]
        )

    def test_empty_crew(self):
        self.assertEqual(
            get_director_profiles({"crew": []}),
            []
        )

    def test_invalid_credits_data(self):
        for credits in [None, [], "invalid", 123]:
            with self.subTest(credits=credits):
                self.assertEqual(
                    get_director_profiles(credits),
                    []
                )

    def test_invalid_crew_data(self):
        for crew in [None, {}, "invalid", 123]:
            with self.subTest(crew=crew):
                self.assertEqual(
                    get_director_profiles({"crew": crew}),
                    []
                )

    def test_invalid_crew_members(self):
        credits = {
            "crew": [
                None,
                "invalid",
                123,
                {"id": 525, "name": "Christopher Nolan", "job": "Director"}
            ]
        }

        self.assertEqual(
            get_director_profiles(credits),
            [{"id": 525, "name": "Christopher Nolan"}]
        )


if __name__ == "__main__":
    unittest.main()
