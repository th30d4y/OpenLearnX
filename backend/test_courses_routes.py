import unittest
from unittest.mock import MagicMock, patch

from flask import Flask
from routes import courses


class CourseRouteTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.register_blueprint(courses.bp, url_prefix="/api/courses")
        self.client = app.test_client()
        self.db = self.enterContext(patch.object(courses, "db", MagicMock()))

    def test_catalog_returns_total_and_bounded_page(self):
        self.db.courses.count_documents.return_value = 4
        cursor = self.db.courses.find.return_value
        cursor.sort.return_value.skip.return_value.limit.return_value = [
            {"_id": "demo-course", "title": "Demo Course", "modules": [{"id": "intro"}]},
        ]
        response = self.client.get("/api/courses?limit=2&skip=3")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers["X-Total-Count"], "4")
        self.assertEqual(response.json[0]["id"], "demo-course")
        cursor.sort.assert_called_once_with("_id", 1)
        cursor.sort.return_value.skip.assert_called_once_with(3)
        cursor.sort.return_value.skip.return_value.limit.assert_called_once_with(2)

    def test_progress_requires_an_authenticated_user(self):
        with patch.object(courses, "resolve_user_identity", return_value={}):
            response = self.client.get("/api/courses/demo-course/progress")
        self.assertEqual(response.status_code, 401)
        self.db.user_courses.find_one.assert_not_called()


if __name__ == "__main__":
    unittest.main()
