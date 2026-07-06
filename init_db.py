"""
Run this once to create all tables and seed the default admin account:

    python init_db.py
"""
from datetime import datetime, timedelta, timezone

from app import create_app
from extensions import db
from models import User, Election, Candidate

app = create_app()

with app.app_context():
    print("DATABASE URI:", app.config.get("SQLALCHEMY_DATABASE_URI"))
    db.create_all()
    print("Tables created.")

    admin_email = app.config["ADMIN_EMAIL"]
    if not User.query.filter_by(email=admin_email).first():
        admin = User(
            full_name=app.config["ADMIN_NAME"],
            email=admin_email,
            voter_id="ADMIN-0001",
            role="admin",
        )
        admin.set_password(app.config["ADMIN_PASSWORD"])
        db.session.add(admin)
        db.session.commit()
        print(f"Admin account created -> {admin_email} / {app.config['ADMIN_PASSWORD']}")
    else:
        print("Admin account already exists, skipping.")

    # Optional: seed a demo election so the UI has something to show immediately.
    if Election.query.count() == 0:
        admin = User.query.filter_by(email=admin_email).first()
        now = datetime.now(timezone.utc)
        demo = Election(
            title="Student Council President — 2026",
            description=(
                "Annual election for the office of Student Council President. "
                "One vote per registered voter. Results are published as soon as "
                "the ballot box closes."
            ),
            start_date=now - timedelta(hours=1),
            end_date=now + timedelta(days=3),
            created_by=admin.id,
        )
        db.session.add(demo)
        db.session.commit()

        candidates = [
            Candidate(election_id=demo.id, name="Amara Okafor", party="Progress Alliance",
                      bio="Third-year Computer Science rep focused on campus Wi-Fi and library hours.",
                      color="#1B2A4A"),
            Candidate(election_id=demo.id, name="Liam Chen", party="Student Voice",
                      bio="Runs the campus sustainability club; wants a bike-share program.",
                      color="#C9A227"),
            Candidate(election_id=demo.id, name="Priya Nair", party="Independent",
                      bio="Focused on mental health resources and extended counseling hours.",
                      color="#2F6F4E"),
        ]
        db.session.add_all(candidates)
        db.session.commit()
        print("Demo election and candidates seeded.")

    print("Database is ready.")
