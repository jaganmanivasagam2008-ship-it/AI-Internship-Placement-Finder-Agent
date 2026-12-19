"""SQLite helpers and clearly labelled demonstration opportunities."""

import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    schema_path = Path(current_app.root_path) / "database" / "schema.sql"
    db.executescript(schema_path.read_text(encoding="utf-8"))
    if db.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0] == 0:
        db.executemany(
            """INSERT INTO opportunities
               (company, title, required_skills, location, compensation,
                opportunity_type, experience, deadline, application_url, description, is_demo)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            demo_opportunities(),
        )
    db.commit()


def demo_opportunities():
    """Return realistic sample records; these are not verified live vacancies."""
    placeholder_url = "https://example.com/demo-application"
    rows = [
        ("DemoTech Labs", "Python Developer Intern", "Python, SQL, Flask, Git", "Bengaluru", "₹15,000/month", "Internship", "Fresher", "2027-03-31", "Build small Python web features with mentor support."),
        ("CampusCloud Demo", "Web Developer Intern", "HTML, CSS, JavaScript, Git", "Remote", "₹12,000/month", "Internship", "Fresher", "2027-04-15", "Create accessible web pages and test them on mobile."),
        ("Sample Analytics Co.", "Data Analyst Intern", "Python, SQL, Excel, Data Visualization", "Hyderabad", "₹18,000/month", "Internship", "Fresher", "2027-04-20", "Explore sample datasets and prepare reports."),
        ("CodeBridge Demo", "Java Developer Intern", "Java, OOP, SQL, Git", "Pune", "₹16,000/month", "Internship", "Fresher", "2027-05-01", "Assist with beginner-friendly Java service tasks."),
        ("FutureML Demo", "AI/ML Intern", "Python, Machine Learning, Pandas, NumPy", "Remote", "₹20,000/month", "Internship", "0-1 years", "2027-05-10", "Experiment with supervised learning on public datasets."),
        ("Northstar Demo Systems", "Software Engineer Trainee", "Java, Python, Data Structures, SQL", "Chennai", "₹4.2 LPA", "Full-time Job", "Fresher", "2027-05-15", "Entry-level training role for graduating students."),
        ("PixelPath Demo", "Frontend Developer", "HTML, CSS, JavaScript, React", "Mumbai", "₹5.0 LPA", "Full-time Job", "0-1 years", "2027-05-20", "Develop responsive interfaces with a product team."),
        ("ServerSpring Demo", "Backend Developer", "Python, Flask, REST APIs, SQL", "Delhi", "₹5.5 LPA", "Full-time Job", "0-1 years", "2027-05-25", "Help maintain APIs and write clear technical notes."),
        ("BuildTogether Demo", "Full-Stack Developer Intern", "JavaScript, React, Node.js, SQL", "Remote", "₹18,000/month", "Internship", "Fresher", "2027-06-01", "Contribute to a supervised learning project."),
        ("Greenfield Demo Group", "Graduate Trainee", "Communication, Excel, Python, SQL", "Kochi", "₹3.8 LPA", "Full-time Job", "Fresher", "2027-06-05", "Rotational graduate programme with technical onboarding."),
        ("BrightByte Demo", "QA Automation Intern", "Python, Selenium, Git, Testing", "Jaipur", "₹14,000/month", "Internship", "Fresher", "2027-06-10", "Write and maintain automated checks for demo software."),
        ("OpenTrail Demo", "Cloud Support Intern", "Linux, Networking, Python, AWS", "Remote", "₹17,000/month", "Internship", "0-1 years", "2027-06-15", "Learn cloud operations in a supervised sandbox."),
        ("TableWise Demo", "Database Intern", "SQL, PostgreSQL, Python, Data Modeling", "Ahmedabad", "₹15,000/month", "Internship", "Fresher", "2027-06-20", "Practice queries and documentation using sample data."),
        ("SecureSteps Demo", "Cybersecurity Trainee", "Linux, Networking, Python, Security Basics", "Noida", "₹4.0 LPA", "Full-time Job", "Fresher", "2027-06-25", "Assist with defensive security checklists and reporting."),
        ("DesignLoop Demo", "UI Developer Intern", "HTML, CSS, JavaScript, Figma", "Indore", "₹13,000/month", "Internship", "Fresher", "2027-06-30", "Turn sample designs into accessible responsive pages."),
    ]
    return [
        (company, title, skills, location, pay, kind, experience, deadline,
         placeholder_url, description)
        for company, title, skills, location, pay, kind, experience, deadline, description in rows
    ]
