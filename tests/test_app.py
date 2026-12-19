"""Focused tests for the most important student and administrator workflows."""

import tempfile
import unittest
import io
from pathlib import Path

from werkzeug.security import generate_password_hash

from app import create_app
from database import init_db


class PlacementFinderTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret-key",
            "DATABASE": str(root / "test.sqlite3"),
            "UPLOAD_FOLDER": str(root / "uploads"),
        })
        with self.app.app_context():
            init_db()
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def csrf_token(self):
        with self.client.session_transaction() as session:
            return session["csrf_token"]

    def register_student(self):
        self.client.get("/register")
        response = self.client.post("/register", data={
            "csrf_token": self.csrf_token(),
            "name": "Student Example",
            "email": "student@example.test",
            "password": "student-password-123",
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        return response

    def test_seed_data_and_opportunity_filters(self):
        response = self.client.get("/opportunities?skill=Python&type=Internship")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Python Developer Intern", response.data)
        self.assertIn(b"DEMO LISTING", response.data)
        remote_search = self.client.get("/opportunities?q=Remote")
        self.assertIn(b"Cloud Support Intern", remote_search.data)
        no_results = self.client.get("/opportunities?company=NoSuchCompany")
        self.assertIn(b"No opportunities match", no_results.data)

    def test_resume_is_validated_and_download_requires_student_login(self):
        self.register_student()
        profile_fields = {
            "csrf_token": self.csrf_token(),
            "name": "Student Example",
            "college": "Example College",
            "degree": "B.Tech",
            "department": "Computer Science",
            "graduation_year": "2027",
            "skills": "Python",
            "preferred_role": "",
            "preferred_location": "",
            "preferred_type": "Both",
            "experience_level": "Fresher",
            "resume": (io.BytesIO(b"%PDF-1.4 demo"), "resume.pdf"),
        }
        uploaded = self.client.post(
            "/profile", data=profile_fields, content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertIn(b"A resume is stored privately", uploaded.data)
        downloaded = self.client.get("/resume")
        self.assertEqual(downloaded.status_code, 200)
        self.assertEqual(downloaded.data, b"%PDF-1.4 demo")
        downloaded.close()
        invalid = self.client.post("/profile", data={
            **{key: value for key, value in profile_fields.items() if key != "resume"},
            "csrf_token": self.csrf_token(),
            "resume": (io.BytesIO(b"not a pdf"), "resume.exe"),
        }, content_type="multipart/form-data")
        self.assertIn(b"Resume must be a PDF, DOC, or DOCX", invalid.data)
        invalid_content = self.client.post("/profile", data={
            **{key: value for key, value in profile_fields.items() if key != "resume"},
            "csrf_token": self.csrf_token(),
            "resume": (io.BytesIO(b"not actually a pdf"), "resume.pdf"),
        }, content_type="multipart/form-data")
        self.assertIn(b"file contents do not look like", invalid_content.data)
        oversized = self.client.post("/profile", data={
            **{key: value for key, value in profile_fields.items() if key != "resume"},
            "csrf_token": self.csrf_token(),
            "resume": (io.BytesIO(b"%PDF-" + b"x" * (5 * 1024 * 1024)), "large.pdf"),
        }, content_type="multipart/form-data", follow_redirects=True)
        self.assertIn(b"Resume must be 5 MB or smaller", oversized.data)
        self.client.post("/logout", data={"csrf_token": self.csrf_token()})
        denied = self.client.get("/resume")
        self.assertEqual(denied.status_code, 302)

    def test_student_profile_recommendations_saves_and_application_status(self):
        self.register_student()
        with self.app.app_context():
            from database import get_db
            self.assertEqual(
                get_db().execute("SELECT COUNT(*) FROM opportunities").fetchone()[0], 15
            )
            opportunity_id = get_db().execute(
                "SELECT id FROM opportunities WHERE title='Python Developer Intern'"
            ).fetchone()["id"]

        profile = self.client.post("/profile", data={
            "csrf_token": self.csrf_token(),
            "name": "Student Example",
            "college": "Example College",
            "degree": "B.Tech",
            "department": "Computer Science",
            "graduation_year": "2027",
            "skills": "Python, SQL, HTML",
            "preferred_role": "Python Developer Intern",
            "preferred_location": "Bengaluru",
            "preferred_type": "Internship",
            "experience_level": "Fresher",
        }, follow_redirects=True)
        self.assertIn(b"Profile saved successfully", profile.data)
        dashboard = self.client.get("/")
        self.assertIn(b"Your Python, SQL skills match this opportunity.", dashboard.data)
        self.assertIn(b"Learning Flask, Git could improve your suitability.", dashboard.data)
        self.assertIn(b"65% match", dashboard.data)

        self.client.post(
            "/opportunities/{}/save".format(opportunity_id),
            data={"csrf_token": self.csrf_token()},
        )
        self.client.post(
            "/opportunities/{}/save".format(opportunity_id),
            data={"csrf_token": self.csrf_token()},
        )
        saved = self.client.get("/saved")
        self.assertEqual(saved.data.count(b"Python Developer Intern"), 1)

        self.client.post(
            "/opportunities/{}/apply".format(opportunity_id),
            data={"csrf_token": self.csrf_token()},
        )
        tracker = self.client.get("/applications")
        self.assertIn(b"Applied", tracker.data)
        application_id = self._application_id()
        changed = self.client.post(
            "/applications/{}/status".format(application_id),
            data={"csrf_token": self.csrf_token(), "status": "Interview"},
            follow_redirects=True,
        )
        self.assertIn(b"Interview", changed.data)

    def _application_id(self):
        with self.app.app_context():
            from database import get_db
            return get_db().execute("SELECT id FROM applications").fetchone()["id"]

    def test_admin_routes_require_admin_session_and_support_crud(self):
        denied = self.client.get("/admin/opportunities")
        self.assertEqual(denied.status_code, 403)
        with self.app.app_context():
            from database import get_db
            get_db().execute(
                "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
                ("teacher", generate_password_hash("teacher-password-123")),
            )
            get_db().commit()
        self.client.get("/login")
        login = self.client.post("/login", data={
            "csrf_token": self.csrf_token(),
            "email": "teacher",
            "password": "teacher-password-123",
        }, follow_redirects=True)
        self.assertEqual(login.status_code, 200)
        create_form = {
            "csrf_token": self.csrf_token(),
            "company": "Test Company",
            "title": "Test Developer",
            "required_skills": "Python, SQL",
            "location": "Remote",
            "compensation": "Not specified",
            "opportunity_type": "Internship",
            "experience": "Fresher",
            "deadline": "2027-12-31",
            "application_url": "https://example.com/test",
            "description": "A test role",
        }
        self.client.post("/admin/opportunities", data=create_form)
        with self.app.app_context():
            from database import get_db
            row = get_db().execute(
                "SELECT id FROM opportunities WHERE title='Test Developer'"
            ).fetchone()
            self.assertIsNotNone(row)
            opportunity_id = row["id"]
        edit_page = self.client.get(
            "/admin/opportunities?edit={}".format(opportunity_id)
        )
        self.assertIn(b"Test Developer", edit_page.data)
        create_form.update({
            "csrf_token": self.csrf_token(),
            "opportunity_id": str(opportunity_id),
            "title": "Edited Test Developer",
        })
        self.client.post("/admin/opportunities", data=create_form)
        with self.app.app_context():
            from database import get_db
            self.assertIsNotNone(get_db().execute(
                "SELECT 1 FROM opportunities WHERE title='Edited Test Developer'"
            ).fetchone())
        response = self.client.post(
            "/admin/opportunities/{}/delete".format(opportunity_id),
            data={"csrf_token": self.csrf_token()},
            follow_redirects=True,
        )
        self.assertIn(b"Opportunity deleted", response.data)


if __name__ == "__main__":
    unittest.main()
