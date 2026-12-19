PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    college TEXT NOT NULL DEFAULT '',
    degree TEXT NOT NULL DEFAULT '',
    department TEXT NOT NULL DEFAULT '',
    graduation_year INTEGER,
    skills TEXT NOT NULL DEFAULT '',
    preferred_role TEXT NOT NULL DEFAULT '',
    preferred_location TEXT NOT NULL DEFAULT '',
    preferred_type TEXT NOT NULL DEFAULT 'Both'
        CHECK (preferred_type IN ('Internship', 'Full-time Job', 'Both')),
    experience_level TEXT NOT NULL DEFAULT 'Fresher'
        CHECK (experience_level IN ('Fresher', '0-1 years', '1-3 years', '3+ years')),
    resume_filename TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT NOT NULL,
    title TEXT NOT NULL,
    required_skills TEXT NOT NULL DEFAULT '',
    location TEXT NOT NULL,
    compensation TEXT NOT NULL DEFAULT 'Not specified',
    opportunity_type TEXT NOT NULL CHECK (opportunity_type IN ('Internship', 'Full-time Job')),
    experience TEXT NOT NULL DEFAULT 'Fresher',
    deadline TEXT NOT NULL,
    application_url TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    is_demo INTEGER NOT NULL DEFAULT 1 CHECK (is_demo IN (0, 1)),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS saved_opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, opportunity_id)
);

CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    opportunity_id INTEGER NOT NULL REFERENCES opportunities(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'Interested'
        CHECK (status IN ('Interested', 'Applied', 'Interview', 'Selected', 'Rejected')),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(student_id, opportunity_id)
);

CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_opportunities_type ON opportunities(opportunity_type);
CREATE INDEX IF NOT EXISTS idx_opportunities_location ON opportunities(location);
CREATE INDEX IF NOT EXISTS idx_saved_student ON saved_opportunities(student_id);
CREATE INDEX IF NOT EXISTS idx_applications_student ON applications(student_id);
