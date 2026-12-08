import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from src import app as app_module
from src import auth


class TeacherAuthTests(unittest.TestCase):
    def setUp(self):
        self.activities = copy.deepcopy(app_module.activities)
        self.temp_dir = tempfile.TemporaryDirectory()
        self.accounts_path = Path(self.temp_dir.name) / "teachers.json"
        self.accounts_path.write_text(
            json.dumps(
                {"teachers": {"coach": auth.hash_password("correct horse battery")}}
            ),
            encoding="utf-8",
        )
        self.accounts_patch = patch.object(
            auth,
            "TEACHER_ACCOUNTS_FILE",
            self.accounts_path,
        )
        self.accounts_patch.start()
        self.client = TestClient(app_module.app)

    def tearDown(self):
        app_module.activities.clear()
        app_module.activities.update(self.activities)
        self.accounts_patch.stop()
        self.temp_dir.cleanup()

    def test_activity_list_is_public_but_signup_requires_teacher(self):
        self.assertEqual(self.client.get("/activities").status_code, 200)

        response = self.client.post(
            "/activities/Chess Club/signup",
            params={"email": "new.student@mergington.edu"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertNotIn(
            "new.student@mergington.edu",
            app_module.activities["Chess Club"]["participants"],
        )

    def test_teacher_can_sign_in_and_manage_signups(self):
        response = self.client.post(
            "/auth/login",
            json={"username": "coach", "password": "correct horse battery"},
        )
        self.assertEqual(response.status_code, 200)

        signup = self.client.post(
            "/activities/Chess Club/signup",
            params={"email": "new.student@mergington.edu"},
        )
        self.assertEqual(signup.status_code, 200)

        unregister = self.client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "new.student@mergington.edu"},
        )
        self.assertEqual(unregister.status_code, 200)

        self.client.post("/auth/logout")
        denied = self.client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "michael@mergington.edu"},
        )
        self.assertEqual(denied.status_code, 401)

    def test_invalid_password_does_not_create_a_session(self):
        response = self.client.post(
            "/auth/login",
            json={"username": "coach", "password": "wrong password"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertFalse(self.client.get("/auth/session").json()["authenticated"])


if __name__ == "__main__":
    unittest.main()
