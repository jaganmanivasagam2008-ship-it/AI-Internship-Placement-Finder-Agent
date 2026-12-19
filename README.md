# AI Internship & Placement Finder Agent

A beginner-friendly college mini-project built with **HTML, CSS, JavaScript, Python Flask, and SQLite**. PlacementPath helps students explore internship and entry-level job examples, estimate how well each role fits their skills, save opportunities, and track application progress.

> **Important:** The 15 listings included with this project are fictional demonstration records. They are clearly marked in the interface and use the reserved `example.com` application URL. They are not verified or live vacancies. The match score is a transparent rule-based estimate, not an AI API result or a selection guarantee.

## Project structure

```text
ai-internship-finder/
├── app.py                         # Flask routes, authentication, validation
├── database.py                    # SQLite helpers and demonstration data
├── recommender.py                 # Explainable skills-and-preferences matching
├── requirements.txt
├── .env.example                   # Copy to .env before running
├── .gitignore
├── README.md
├── database/
│   └── schema.sql                 # Tables, constraints, and indexes
├── instance/
│   └── uploads/                   # Private resumes and local SQLite database
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── profile.html
│   ├── opportunities.html
│   ├── saved.html
│   ├── applications.html
│   ├── admin.html
│   ├── error.html
│   └── partials/
│       └── opportunity_card.html
├── static/
│   ├── css/style.css
│   └── js/script.js
└── docs/                          # GitHub Pages public demo
    ├── index.html
    ├── style.css
    └── app.js
```

The SQLite file and resume uploads are created under `instance/`, outside Flask's public `static/` directory. They are ignored by Git.

## Requirements

- Windows 10/11
- Python 3.10 or later (check with `py --version`)
- Visual Studio Code and its Python extension
- No external API or font download is required at runtime

## Run in VS Code on Windows

1. Open the `ai-internship-finder` folder in VS Code using **File → Open Folder**.
2. Open **Terminal → New Terminal** (PowerShell) and create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

3. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation for this terminal, run:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

4. Install the two small dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Create a local environment file and generate a secret key:

   ```powershell
   Copy-Item .env.example .env
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

   Open `.env` and replace the example `SECRET_KEY` with the generated value. Keep `.env` private and do not commit it.

6. Create the database tables and insert the 15 demo records:

   ```powershell
   python -m flask --app app init-db
   ```

7. (Optional) Create an administrator account. Enter a username and a password of at least 12 characters when prompted:

   ```powershell
   python -m flask --app app create-admin
   ```

   No administrator username or password is preconfigured or hardcoded.

8. Start the development server:

   ```powershell
   python app.py
   ```

9. Open **http://127.0.0.1:5000** in a browser. Stop the server with `Ctrl+C`.

The Flask debug server is for local development only. Do not expose it to the public internet.
For an HTTPS deployment, set `COOKIE_SECURE=1` in the environment so browsers only send the session cookie over HTTPS.

## Public demo with GitHub Pages

The `docs/` folder is a static, browser-only showcase that can be served free by GitHub Pages. It supports opportunity search and filters, local profile preferences, estimated matching, saved opportunities, and application tracking. Its data is kept in that visitor's browser using `localStorage`; it is not sent to SQLite or shared between visitors. This preview does **not** provide real student authentication, private resume uploads, or admin CRUD. Use the Flask + SQLite app above for those features and for assessment of the backend.

To publish the static preview, open the repository's **Settings → Pages**, select **Deploy from a branch**, choose branch **main** and folder **/docs**, then save. GitHub will publish it at:

```text
https://jaganmanivasagam2008-ship-it.github.io/AI-Internship-Placement-Finder-Agent/
```

The first publish may take a few minutes. Subsequent commits to `docs/` update the page automatically. GitHub Pages is the stable free public preview; it does not host or run Flask.

## Free online deployment with PythonAnywhere

The project is compatible with PythonAnywhere's free web-app option and keeps the existing SQLite database and private resume files under the app's `instance/` folder. This folder is on the account filesystem, not the public `static/` folder. Free accounts have service and resource limits; check the provider's current plan details. Never commit your `.env` or database.

> I cannot create a hosting account or accept provider terms for you. Complete the account setup yourself; after your web app is created, its public URL is `https://YOUR-PYTHONANYWHERE-USERNAME.pythonanywhere.com`.

1. Create/sign in to a PythonAnywhere account and create a **Flask** web app using the free option, if available for your account.
2. In a PythonAnywhere Bash console, clone this repository and make a virtual environment:

   ```bash
   cd ~
   git clone https://github.com/jaganmanivasagam2008-ship-it/AI-Internship-Placement-Finder-Agent.git
   cd AI-Internship-Placement-Finder-Agent
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Generate a secret, then save it in a `.env` file in the project directory. Keep the output private:

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   nano .env
   ```

   Put these lines in `.env`, replacing the secret with the generated value:

   ```text
   SECRET_KEY=PASTE_YOUR_RANDOM_SECRET_HERE
   FLASK_DEBUG=0
   COOKIE_SECURE=1
   ```

   Save and exit the editor. The repository's `.gitignore` excludes `.env`.

4. Initialize the database and (optionally) create the administrator in the same activated virtual environment:

   ```bash
   python -m flask --app app init-db
   python -m flask --app app create-admin
   ```

   The database file is `instance/placement_finder.sqlite3`; uploaded resumes are in `instance/uploads/`.

5. In the PythonAnywhere **Web** tab, set the source code and working directory to:

   ```text
   /home/YOUR-PYTHONANYWHERE-USERNAME/AI-Internship-Placement-Finder-Agent
   ```

   Set the virtualenv path to:

   ```text
   /home/YOUR-PYTHONANYWHERE-USERNAME/AI-Internship-Placement-Finder-Agent/.venv
   ```

6. Open the WSGI configuration file linked from that Web tab. Replace its contents with the following, changing the username:

   ```python
   import sys

   project_home = "/home/YOUR-PYTHONANYWHERE-USERNAME/AI-Internship-Placement-Finder-Agent"
   if project_home not in sys.path:
       sys.path.insert(0, project_home)

   from wsgi import application
   ```

7. Click **Reload** in the Web tab and visit `https://YOUR-PYTHONANYWHERE-USERNAME.pythonanywhere.com`.

For code updates later, use `git pull` from the project directory, activate `.venv`, install any changed requirements, and click **Reload**. Do not delete the `instance/` directory: it contains the SQLite database and uploaded files.

## Feature walkthrough / testing checklist

1. **Dashboard:** See the total listing count, recently added demo opportunities, and the clear demo-data notice.
2. **Browse and filter:** Open **Find opportunities**. Search by role, skill, location, company, type, or experience. Clear filters and try a search with no results.
3. **Student account:** Register using an email address and a password of at least eight characters. Log out and log in again.
4. **Profile and resume:** Fill in education, year, comma-separated skills, and preferences. Upload a PDF, DOC, or DOCX up to 5 MB. Try a wrong extension or a file over the limit to see validation. The resume download route requires the owning student's session.
5. **Recommendations:** With skills such as `Python, SQL, HTML`, see skill overlap, missing skills to learn, an estimated score, and the explanation. Change preferred role/location/type and observe ranking changes.
6. **Saved opportunities:** Save the same listing twice; it remains a single saved entry. Open **Saved** and remove it.
7. **Application tracking:** Choose **Track application**, then change its status among Interested, Applied, Interview, Selected, and Rejected.
8. **Admin authorization:** Without admin login, directly visit `/admin/opportunities` and confirm access is denied. Log in using the administrator credentials created above. Add, edit, and delete an opportunity.
9. **Demo links:** The sample Apply Now links use `example.com`; they intentionally do not claim to submit a real application.

## How the recommendation works

This project uses a small, explainable Python algorithm in `recommender.py`; it does not call an AI service.

1. Split comma/semicolon-separated student and opportunity skills, trim whitespace, and compare case-insensitively.
2. Award up to **70 points** in proportion to the opportunity's required skills that the student already lists.
3. Add up to **15 points** if the preferred role matches the title, **10** for a preferred location (or **5** for remote), and **5** for a compatible opportunity type. A type mismatch subtracts 10 points.
4. Clamp the final estimate to 0–100, sort highest first, and show matched skills, skills not listed by the student, and a plain-language explanation.

For example, Python and SQL match a role requiring Python, SQL, and Flask; Flask is shown as a skill to learn. Scores are estimates based on the entered profile, not a promise of an interview or selection.

## Database design

All tables use integer primary keys and parameterized SQL (`?` placeholders). Foreign keys are enabled on database connections.

| Table | Purpose and important constraints |
|---|---|
| `students` | Student account and profile; unique case-insensitive email; stores only a password hash and a private random resume filename. |
| `opportunities` | Role details, type, deadline, application URL, and a `is_demo` marker. |
| `saved_opportunities` | Student-to-opportunity relation; unique pair prevents duplicate saves; deletes cascade with parent records. |
| `applications` | Student's tracker status and update time; unique student/opportunity pair; status is checked against the five allowed values. |
| `admins` | Separate administrator username and password hash; administrator routes require this role in the server session. |

`database/schema.sql` creates the tables and indexes. `database.py` inserts 15 sample opportunities when the opportunities table is empty.

## System architecture

```text
Student/Admin browser
        │ HTML forms, CSS, small JavaScript interactions
        ▼
Flask application (app.py)
  ├─ sessions, role checks, validation, private resume route
  ├─ recommender.py (local rule-based estimate)
  └─ database.py ── parameterized SQLite queries
                         ├─ instance/placement_finder.sqlite3
                         └─ instance/uploads/ (not publicly served)
```

## Project abstract

Students often need to compare early-career opportunities against their skills, preferred roles, and location. This project provides a small local web application for browsing example internships and entry-level positions, receiving explainable skill-match estimates, maintaining a shortlist, and tracking application statuses. Flask handles requests and authentication, SQLite stores profiles and opportunities, and a local Python algorithm ranks roles without paid services. Demo records are clearly identified so they cannot be confused with verified vacancies.

## Problem statement

Students may have difficulty organizing suitable internships and entry-level roles and remembering the state of each application. A simple, accessible tool is needed to search and compare opportunities with their current skills and preferences while keeping profile and resume data private.

## Objectives

- Provide a responsive, approachable student dashboard and opportunity search.
- Store student profile, saved roles, and application statuses in SQLite.
- Rank roles using understandable skills and preference rules.
- Explain matching skills and identify skills a student could learn.
- Protect accounts and administrator operations with password hashes and server-side authorization.
- Keep resume files private and clearly label fictional demonstration opportunities.

## Existing system and proposed system

**Existing approach:** Students may use unrelated job boards, spreadsheets, or notes. They manually compare requirements and track application progress separately.

**Proposed system:** PlacementPath combines a searchable demonstration listing catalogue, student profile, rule-based estimated matching, saved roles, and a personal application tracker in one local Flask app. Admins can manage listings through authenticated routes.

## Key features and advantages

- Simple filters and a mobile-friendly responsive layout.
- Skills and preferences influence a transparent, estimated recommendation score.
- Missing skills are surfaced as learning suggestions.
- Passwords are hashed; admin pages have server-enforced authorization.
- Resume file extensions and upload size are checked, filenames are randomized, and files are stored outside `static/`.
- Duplicate saved opportunities and duplicate application tracker records are prevented by database constraints.
- No paid API or external database is needed.
- Demo openings are marked as examples, with non-operational placeholder links.

## Limitations and future enhancements

- Demo data is fictional; a real service would need verified listings, expiry handling, and employer consent.
- Matching uses exact skill names and simple preferences; it does not parse resumes or use a machine-learning model.
- Authentication is intentionally small for a local student project; a production deployment would need additional operational security and account recovery.
- Possible next steps: verified opportunity imports, skill aliases, pagination, email notifications, multi-admin audit history, and deployment behind HTTPS with a production WSGI server.

## Simple demonstration script

1. Explain the problem and show the dashboard's clear sample-data label.
2. Search for “Python” and filter to internships.
3. Register a student and fill their profile with `Python, SQL, HTML`, a preferred role, and location.
4. Explain the estimated match and any missing skills; point out that it is not a selection guarantee.
5. Save one listing and show it on the Saved page.
6. Track another listing and change its status to Interview.
7. Show that `/admin/opportunities` denies a student session.
8. Log in as the separately created admin, add/edit/delete a sample listing, and explain the role check.
9. Finish by pointing to private resume storage, the schema, and the future-enhancement ideas.

## Viva questions with easy answers

**1. What does this project do?**  
It helps students explore example internships and jobs, estimate skill fit, save opportunities, and track application progress.

**2. What is Flask?**  
Flask is a lightweight Python web framework used here to map URLs to application logic and HTML pages.

**3. Why use SQLite?**  
SQLite is a small file-based relational database that is easy to run locally without a separate database server.

**4. Is this connected to an AI API?**  
No. It uses a local, rule-based matching algorithm. The score is an estimate, not a real AI prediction or selection guarantee.

**5. How is the match score calculated?**  
Skill overlap contributes up to 70 points; preferred role, location, and opportunity type contribute smaller adjustments. The result is clamped between 0 and 100.

**6. How are duplicate saved opportunities prevented?**  
The `saved_opportunities` table has a unique constraint on the student and opportunity IDs, and the route uses `INSERT OR IGNORE`.

**7. How are passwords protected?**  
Only Werkzeug-generated password hashes are stored. Login verifies the entered password against the hash.

**8. How is the admin page protected?**  
Routes use an administrator-only server-side check. Hiding a link in the page is not the security control.

**9. Where are resumes saved?**  
They are stored with random filenames in `instance/uploads/`, outside the public static folder. The download route requires the matching student's login.

**10. How does the app help prevent SQL injection?**  
User-provided values are passed as SQL parameters rather than concatenated into query strings.

**11. What is a foreign key?**  
A foreign key links a record to a valid record in another table. Here it connects saved roles and applications to students and opportunities.

**12. Are the demo vacancies real?**  
No. They are fictional examples, marked as demo listings, and their application link is a placeholder.

**13. What could be improved next?**  
Verified live listings, better skill synonym handling, notifications, pagination, and a production-ready deployment setup.

## Common errors

| Problem | Solution |
|---|---|
| `py` is not recognized | Install Python from python.org, enable the PATH option, reopen VS Code, and check `py --version`. |
| PowerShell says scripts are disabled | Run the process-scoped execution-policy command in the setup section, then activate the environment again. |
| `No module named flask` | Activate `.venv` and run `pip install -r requirements.txt` from the project directory. |
| `Could not locate a Flask application` | Confirm the terminal is in this folder and use `python -m flask --app app init-db`. |
| `no such table` | Initialize the database with `python -m flask --app app init-db`; stop and restart the app if needed. |
| Admin login fails | Create the admin with `python -m flask --app app create-admin`; administrator login uses the username in the login field. |
| Resume too large or unsupported | Use a PDF, DOC, or DOCX file no larger than 5 MB. |
| Port 5000 is already in use | Close the other local server or set a different port in the final `app.run` call for your own local copy. |
| Session expires after restart | Set a stable random `SECRET_KEY` in `.env` and restart the app. |

## Automated checks

Run the focused tests from the project folder with the virtual environment activated:

```powershell
python -m unittest discover -s tests -v
```
