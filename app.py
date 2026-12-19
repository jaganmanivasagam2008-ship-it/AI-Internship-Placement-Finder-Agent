"""Student placement finder built with Flask and SQLite."""

import os
import re
import secrets
import hmac
import sqlite3
from datetime import date
from functools import wraps
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
import click
from flask import (
    Flask, abort, flash, g, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from database import close_db, get_db, init_db
from recommender import rank_opportunities

load_dotenv()

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".doc", ".docx"}
MAX_RESUME_SIZE = 5 * 1024 * 1024
APPLICATION_STATUSES = ("Interested", "Applied", "Interview", "Selected", "Rejected")
OPPORTUNITY_TYPES = ("Internship", "Full-time Job")


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
        DATABASE=str(Path(app.instance_path) / "placement_finder.sqlite3"),
        UPLOAD_FOLDER=str(Path(app.instance_path) / "uploads"),
        MAX_CONTENT_LENGTH=MAX_RESUME_SIZE + 64 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "0") == "1",
    )
    if test_config:
        app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(create_admin_command)

    @app.before_request
    def load_user():
        if request.method == "POST":
            submitted_token = request.form.get("csrf_token", "")
            session_token = session.get("csrf_token", "")
            if not session_token or not hmac.compare_digest(submitted_token, session_token):
                abort(400)
        g.student = None
        g.admin = None
        if session.get("student_id"):
            g.student = get_db().execute(
                "SELECT * FROM students WHERE id = ?", (session["student_id"],)
            ).fetchone()
            if g.student is None:
                session.clear()
        if session.get("admin_id"):
            g.admin = get_db().execute(
                "SELECT * FROM admins WHERE id = ?", (session["admin_id"],)
            ).fetchone()
            if g.admin is None:
                session.clear()

    @app.context_processor
    def inject_navigation_state():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(32)
        return {"current_student": g.get("student"), "current_admin": g.get("admin")}

    @app.errorhandler(413)
    def file_too_large(_error):
        flash("That file is over the 5 MB limit. Please choose a smaller resume.", "error")
        return redirect(url_for("profile"))

    @app.route("/")
    def index():
        db = get_db()
        totals = db.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
        recent = db.execute(
            "SELECT * FROM opportunities ORDER BY created_at DESC, id DESC LIMIT 4"
        ).fetchall()
        recommended = []
        if g.student:
            all_opportunities = db.execute(
                "SELECT * FROM opportunities ORDER BY id DESC"
            ).fetchall()
            recommended = rank_opportunities(g.student, all_opportunities)[:3]
        saved_count = 0
        if g.student:
            saved_count = db.execute(
                "SELECT COUNT(*) FROM saved_opportunities WHERE student_id = ?",
                (g.student["id"],),
            ).fetchone()[0]
        return render_template(
            "index.html", total=totals, recent=recent,
            recommended=recommended, saved_count=saved_count,
        )

    @app.route("/register", methods=("GET", "POST"))
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            if len(name) < 2:
                flash("Please enter your name (at least 2 characters).", "error")
            elif not valid_email(email):
                flash("Enter a valid email address.", "error")
            elif len(password) < 8:
                flash("Choose a password with at least 8 characters.", "error")
            else:
                try:
                    cursor = get_db().execute(
                        """INSERT INTO students (name, email, password_hash)
                           VALUES (?, ?, ?)""",
                        (name, email, generate_password_hash(password)),
                    )
                    get_db().commit()
                    session.clear()
                    session["student_id"] = cursor.lastrowid
                    flash("Your student account is ready. Complete your profile when you can.", "success")
                    return redirect(url_for("profile"))
                except sqlite3.IntegrityError as error:
                    get_db().rollback()
                    if "UNIQUE constraint failed" in str(error):
                        flash("That email already has an account. Please log in.", "error")
                    else:
                        raise
        return render_template("register.html")

    @app.route("/login", methods=("GET", "POST"))
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            student = get_db().execute(
                "SELECT * FROM students WHERE email = ?", (email,)
            ).fetchone()
            admin = get_db().execute(
                "SELECT * FROM admins WHERE username = ?", (email,)
            ).fetchone()
            if student and check_password_hash(student["password_hash"], password):
                session.clear()
                session["student_id"] = student["id"]
                flash("Welcome back, " + student["name"] + "!", "success")
                return redirect(url_for("index"))
            if admin and check_password_hash(admin["password_hash"], password):
                session.clear()
                session["admin_id"] = admin["id"]
                flash("Administrator signed in.", "success")
                return redirect(url_for("admin_opportunities"))
            flash("We couldn't match that email/username and password.", "error")
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        flash("You are now signed out.", "success")
        return redirect(url_for("index"))

    @app.route("/profile", methods=("GET", "POST"))
    @student_required
    def profile():
        if request.method == "POST":
            form = request.form
            name = form.get("name", "").strip()
            college = form.get("college", "").strip()
            degree = form.get("degree", "").strip()
            department = form.get("department", "").strip()
            year_text = form.get("graduation_year", "").strip()
            skills = form.get("skills", "").strip()
            role = form.get("preferred_role", "").strip()
            location = form.get("preferred_location", "").strip()
            preferred_type = form.get("preferred_type", "Both")
            experience = form.get("experience_level", "Fresher")
            if len(name) < 2 or not college or not degree or not department:
                flash("Name, college, degree, and department are required.", "error")
            elif not year_text.isdigit() or not 2000 <= int(year_text) <= 2100:
                flash("Enter a graduation year between 2000 and 2100.", "error")
            elif preferred_type not in ("Internship", "Full-time Job", "Both"):
                flash("Choose a valid preferred opportunity type.", "error")
            elif experience not in ("Fresher", "0-1 years", "1-3 years", "3+ years"):
                flash("Choose a valid experience level.", "error")
            else:
                resume_filename = g.student["resume_filename"]
                uploaded = request.files.get("resume")
                new_resume = None
                if uploaded and uploaded.filename:
                    extension = Path(uploaded.filename).suffix.lower()
                    if extension not in ALLOWED_RESUME_EXTENSIONS:
                        flash("Resume must be a PDF, DOC, or DOCX file.", "error")
                        return render_template("profile.html", profile=request.form)
                    if not uploaded.stream.seekable():
                        flash("We couldn't read that resume. Please choose it again.", "error")
                        return render_template("profile.html", profile=request.form)
                    uploaded.stream.seek(0, os.SEEK_END)
                    file_size = uploaded.stream.tell()
                    uploaded.stream.seek(0)
                    if file_size > MAX_RESUME_SIZE:
                        flash("Resume must be 5 MB or smaller.", "error")
                        return render_template("profile.html", profile=request.form)
                    signature = uploaded.stream.read(8)
                    uploaded.stream.seek(0)
                    valid_signatures = {
                        ".pdf": signature.startswith(b"%PDF-"),
                        ".doc": signature.startswith(bytes.fromhex("D0CF11E0A1B11AE1")),
                        ".docx": signature.startswith(b"PK\x03\x04"),
                    }
                    if not valid_signatures[extension]:
                        flash("The file contents do not look like the selected resume type.", "error")
                        return render_template("profile.html", profile=request.form)
                    new_resume = secrets.token_hex(16) + extension
                    uploaded.save(Path(app.config["UPLOAD_FOLDER"]) / new_resume)
                    resume_filename = new_resume

                get_db().execute(
                    """UPDATE students SET name=?, college=?, degree=?, department=?,
                       graduation_year=?, skills=?, preferred_role=?, preferred_location=?,
                       preferred_type=?, experience_level=?, resume_filename=? WHERE id=?""",
                    (name, college, degree, department, int(year_text), skills, role,
                     location, preferred_type, experience, resume_filename, g.student["id"]),
                )
                get_db().commit()
                if new_resume and g.student["resume_filename"]:
                    old_file = Path(app.config["UPLOAD_FOLDER"]) / g.student["resume_filename"]
                    if old_file.exists():
                        old_file.unlink()
                flash("Profile saved successfully.", "success")
                return redirect(url_for("profile"))
        return render_template("profile.html", profile=g.student)

    @app.get("/resume")
    @student_required
    def download_resume():
        from flask import send_from_directory

        filename = g.student["resume_filename"]
        if not filename:
            abort(404)
        return send_from_directory(
            app.config["UPLOAD_FOLDER"], filename, as_attachment=True,
            download_name="student-resume" + Path(filename).suffix,
        )

    @app.get("/opportunities")
    def opportunities():
        filters = {
            "q": request.args.get("q", "").strip(),
            "skill": request.args.get("skill", "").strip(),
            "location": request.args.get("location", "").strip(),
            "type": request.args.get("type", "").strip(),
            "company": request.args.get("company", "").strip(),
            "experience": request.args.get("experience", "").strip(),
        }
        clauses, params = [], []
        if filters["q"]:
            clauses.append(
                "(title LIKE ? OR company LIKE ? OR location LIKE ? OR required_skills LIKE ?)"
            )
            params.extend(["%" + filters["q"] + "%"] * 4)
        for key, column in (("location", "location"), ("company", "company")):
            if filters[key]:
                clauses.append(column + " LIKE ?")
                params.append("%" + filters[key] + "%")
        if filters["skill"]:
            clauses.append("required_skills LIKE ?")
            params.append("%" + filters["skill"] + "%")
        if filters["type"] in OPPORTUNITY_TYPES:
            clauses.append("opportunity_type = ?")
            params.append(filters["type"])
        if filters["experience"]:
            clauses.append("experience LIKE ?")
            params.append("%" + filters["experience"] + "%")
        sql = "SELECT * FROM opportunities"
        if clauses:
            sql += " WHERE " + " AND ".join(clauses)
        results = get_db().execute(sql + " ORDER BY id DESC", params).fetchall()
        saved_ids = set()
        if g.student:
            saved_ids = {
                row["opportunity_id"] for row in get_db().execute(
                    "SELECT opportunity_id FROM saved_opportunities WHERE student_id=?",
                    (g.student["id"],),
                )
            }
            results = rank_opportunities(g.student, results)
        return render_template(
            "opportunities.html", opportunities=results, filters=filters,
            saved_ids=saved_ids, today=date.today().isoformat(),
        )

    @app.post("/opportunities/<int:opportunity_id>/save")
    @student_required
    def save_opportunity(opportunity_id):
        if not opportunity_exists(opportunity_id):
            abort(404)
        get_db().execute(
            "INSERT OR IGNORE INTO saved_opportunities (student_id, opportunity_id) VALUES (?, ?)",
            (g.student["id"], opportunity_id),
        )
        get_db().commit()
        flash("Opportunity saved to your list.", "success")
        return redirect(request.referrer or url_for("saved_opportunities"))

    @app.get("/saved")
    @student_required
    def saved_opportunities():
        rows = get_db().execute(
            """SELECT o.* FROM opportunities o JOIN saved_opportunities s
               ON s.opportunity_id=o.id WHERE s.student_id=? ORDER BY s.saved_at DESC""",
            (g.student["id"],),
        ).fetchall()
        return render_template("saved.html", opportunities=rows)

    @app.post("/opportunities/<int:opportunity_id>/unsave")
    @student_required
    def unsave_opportunity(opportunity_id):
        get_db().execute(
            "DELETE FROM saved_opportunities WHERE student_id=? AND opportunity_id=?",
            (g.student["id"], opportunity_id),
        )
        get_db().commit()
        flash("Opportunity removed from saved jobs.", "success")
        return redirect(request.referrer or url_for("saved_opportunities"))

    @app.get("/applications")
    @student_required
    def applications():
        rows = get_db().execute(
            """SELECT a.id AS application_id, a.status, a.updated_at, o.*
               FROM applications a JOIN opportunities o ON o.id=a.opportunity_id
               WHERE a.student_id=? ORDER BY a.updated_at DESC""",
            (g.student["id"],),
        ).fetchall()
        return render_template("applications.html", applications=rows, statuses=APPLICATION_STATUSES)

    @app.post("/opportunities/<int:opportunity_id>/apply")
    @student_required
    def apply_to_opportunity(opportunity_id):
        if not opportunity_exists(opportunity_id):
            abort(404)
        get_db().execute(
            """INSERT INTO applications (student_id, opportunity_id, status)
               VALUES (?, ?, 'Applied')
               ON CONFLICT(student_id, opportunity_id)
               DO UPDATE SET status='Applied', updated_at=CURRENT_TIMESTAMP""",
            (g.student["id"], opportunity_id),
        )
        get_db().commit()
        flash("Added to your application tracker. Use Apply Now to visit the listed link.", "success")
        return redirect(url_for("applications"))

    @app.post("/applications/<int:application_id>/status")
    @student_required
    def update_application_status(application_id):
        status = request.form.get("status", "")
        if status not in APPLICATION_STATUSES:
            flash("Choose a valid application status.", "error")
        else:
            cursor = get_db().execute(
                """UPDATE applications SET status=?, updated_at=CURRENT_TIMESTAMP
                   WHERE id=? AND student_id=?""",
                (status, application_id, g.student["id"]),
            )
            get_db().commit()
            if cursor.rowcount == 0:
                abort(404)
            flash("Application status updated.", "success")
        return redirect(url_for("applications"))

    @app.route("/admin/opportunities", methods=("GET", "POST"))
    @admin_required
    def admin_opportunities():
        editing = None
        edit_id = request.args.get("edit", type=int)
        if edit_id:
            editing = get_db().execute(
                "SELECT * FROM opportunities WHERE id=?", (edit_id,)
            ).fetchone()
            if editing is None:
                abort(404)
            editing = dict(editing)
        if request.method == "POST":
            values, error = validate_opportunity_form(request.form)
            opportunity_id = request.form.get("opportunity_id", type=int)
            if error:
                flash(error, "error")
                editing = request.form
            elif opportunity_id:
                get_db().execute(
                    """UPDATE opportunities SET company=?, title=?, required_skills=?,
                       location=?, compensation=?, opportunity_type=?, experience=?,
                       deadline=?, application_url=?, description=? WHERE id=?""",
                    (*values, opportunity_id),
                )
                get_db().commit()
                flash("Opportunity updated.", "success")
                return redirect(url_for("admin_opportunities"))
            else:
                get_db().execute(
                    """INSERT INTO opportunities
                       (company, title, required_skills, location, compensation,
                        opportunity_type, experience, deadline, application_url, description, is_demo)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)""",
                    values,
                )
                get_db().commit()
                flash("Opportunity added.", "success")
                return redirect(url_for("admin_opportunities"))
        rows = get_db().execute("SELECT * FROM opportunities ORDER BY id DESC").fetchall()
        return render_template("admin.html", opportunities=rows, editing=editing)

    @app.post("/admin/opportunities/<int:opportunity_id>/delete")
    @admin_required
    def delete_opportunity(opportunity_id):
        get_db().execute("DELETE FROM opportunities WHERE id=?", (opportunity_id,))
        get_db().commit()
        flash("Opportunity deleted.", "success")
        return redirect(url_for("admin_opportunities"))

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", title="Page not found",
                               message="We couldn't find that page or opportunity."), 404

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template(
            "error.html", title="Access restricted",
            message="This area is only available to an authorized administrator.",
        ), 403

    @app.errorhandler(400)
    def bad_request(_error):
        return render_template(
            "error.html", title="Request could not be verified",
            message="Refresh the page and try again. Your session may have expired.",
        ), 400

    return app


def valid_email(email):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email))


def opportunity_exists(opportunity_id):
    return get_db().execute(
        "SELECT 1 FROM opportunities WHERE id=?", (opportunity_id,)
    ).fetchone() is not None


def student_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.student:
            flash("Please log in with your student account to continue.", "error")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


def validate_opportunity_form(form):
    values = tuple(form.get(key, "").strip() for key in (
        "company", "title", "required_skills", "location", "compensation",
        "opportunity_type", "experience", "deadline", "application_url", "description",
    ))
    company, title, skills, location, compensation, kind, experience, deadline, link, description = values
    if not company or not title or not location or not skills:
        return values, "Company, title, skills, and location are required."
    if kind not in OPPORTUNITY_TYPES:
        return values, "Choose Internship or Full-time Job."
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", deadline):
        return values, "Enter the deadline in YYYY-MM-DD format."
    try:
        date.fromisoformat(deadline)
    except ValueError:
        return values, "Enter a valid calendar date for the deadline."
    parsed = urlparse(link)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return values, "Enter a valid application URL beginning with http:// or https://."
    if not compensation:
        compensation = "Not specified"
        values = (*values[:4], compensation, *values[5:])
    if not experience:
        experience = "Fresher"
        values = (*values[:6], experience, *values[7:])
    return values, None


@click.command("init-db")
def init_db_command():
    init_db()
    print("Database initialized with 15 clearly labelled demo opportunities.")


@click.command("create-admin")
def create_admin_command():
    username = click.prompt("Administrator username")
    password = click.prompt("Administrator password", hide_input=True, confirmation_prompt=True)
    if not username.strip():
        raise click.ClickException("Administrator username cannot be empty.")
    if len(password) < 12:
        raise click.ClickException("Use an administrator password with at least 12 characters.")
    db = get_db()
    try:
        db.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            (username.strip(), generate_password_hash(password)),
        )
        db.commit()
    except sqlite3.IntegrityError as error:
        db.rollback()
        if "UNIQUE constraint failed" in str(error):
            raise click.ClickException("That administrator username already exists.") from error
        raise
    print("Administrator created. Keep the password private.")


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")
