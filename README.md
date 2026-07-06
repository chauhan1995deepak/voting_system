# VoteSecure — Online Voting Management System

A full-stack online voting system built with **Python (Flask)** and **PostgreSQL**.
Voters register, log in, and cast one vote per election; administrators create
elections, add candidates, and watch live results.

## Features

- **Voter accounts** — signup/login with hashed passwords (Werkzeug), unique email + voter ID
- **Admin console** — create elections, add/remove candidates, live vote tally
- **One vote per election** — enforced with a database unique constraint (`election_id`, `voter_id`), not just app logic
- **Election lifecycle** — upcoming / active / closed, computed from start/end timestamps
- **Vote receipts** — unique receipt code issued the moment a vote is recorded
- **Results page** — animated bar chart, live while open, final once closed
- **CSRF protection** on every form (Flask-WTF)
- **Role-based access** — `admin_required` decorator guards every admin route
- Distinctive, custom-designed UI (no template framework) — ink-blue / gold / paper
  palette with a ballot-stub card motif and wax-seal vote receipt

## Tech stack

| Layer      | Technology                          |
|------------|--------------------------------------|
| Backend    | Python 3.12, Flask, Flask-Login, Flask-WTF |
| Database   | PostgreSQL, SQLAlchemy ORM          |
| Frontend   | Jinja2 templates, hand-written CSS, vanilla JS |
| Auth       | Session-based via Flask-Login, Werkzeug password hashing |

## Project structure

```
voting_system/
├── app.py                # Flask app factory + entry point
├── config.py              # Configuration (reads .env)
├── extensions.py          # db, login_manager, csrf instances
├── models.py               # User, Election, Candidate, Vote
├── forms.py                 # WTForms: signup, login, election, candidate
├── init_db.py                 # Creates tables + seeds admin/demo data
├── requirements.txt
├── .env.example
├── routes/
│   ├── auth.py            # /auth/signup, /auth/login, /auth/logout
│   ├── main.py             # landing page, voter dashboard, ballot, results
│   └── admin.py             # admin dashboard, election & candidate management
├── templates/
│   ├── base.html, index.html, dashboard.html, election_detail.html,
│   │   vote_receipt.html, results.html
│   ├── auth/ (login.html, signup.html)
│   ├── admin/ (dashboard, create_election, election_manage, add_candidate)
│   └── errors/404.html
└── static/
    ├── css/style.css       # full design system
    └── js/main.js          # ballot confirmation, countdowns, animated bars
```

## Setup

### 1. Install PostgreSQL and create a database

```sql
CREATE DATABASE voting_system;
```

### 2. Clone the project and install dependencies

```bash
cd voting_system
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your real `DATABASE_URL`, a random `SECRET_KEY`, and (optionally)
the default admin email/password.

### 4. Initialize the database

```bash
python init_db.py
```

This creates all tables, an admin account (printed to the console), and a demo
election with three candidates so the UI has content immediately.

### 5. Run the app

```bash
python app.py
```

Visit **http://127.0.0.1:5000**. Log in with the admin credentials printed by
`init_db.py` to reach `/admin`, or register a new voter account to cast a vote.

## How voting integrity is enforced

- `Vote` has a `UniqueConstraint(election_id, voter_id)` — the database itself
  rejects a second vote, even if application logic were bypassed.
- Votes can only be cast while `Election.status == "active"` (server-checked,
  not just hidden in the UI).
- Candidates that have already received votes cannot be deleted, preserving
  the audit trail.
- Every vote gets a random receipt code (`VS-XXXXXXXXXX`) that proves a vote
  was recorded without revealing the choice to anyone but the voter.

## Extending it

- Add email verification on signup
- Add multi-factor authentication for admin accounts
- Add a `Position` model to support elections with multiple offices per ballot
- Export results to PDF/CSV from the admin console
- Add rate limiting on login (Flask-Limiter) to slow brute-force attempts
