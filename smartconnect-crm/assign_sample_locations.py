"""One-time helper: give the SAMPLE leads a city and state so the Lead Map has something to show.

Only leads that have no location yet are changed. About two thirds are placed in the
Chicago area and the rest in nearby Midwest cities. This is simulated demo data, not real
customer addresses. Run:  python assign_sample_locations.py
"""
import random

from app import create_app, db
from app.models import Lead
from app.schema import ensure_lead_location_columns
from app.services.geo import apply_location

CHICAGO_AREA = [
    ("Chicago", "IL"), ("Chicago", "IL"), ("Chicago", "IL"), ("Naperville", "IL"),
    ("Evanston", "IL"), ("Schaumburg", "IL"), ("Oak Park", "IL"), ("Aurora", "IL"),
    ("Joliet", "IL"), ("Gary", "IN"), ("University Park", "IL"),
]
ELSEWHERE = [
    ("Milwaukee", "WI"), ("Indianapolis", "IN"), ("Detroit", "MI"), ("Madison", "WI"),
    ("St. Louis", "MO"), ("Minneapolis", "MN"), ("Columbus", "OH"),
]

app = create_app()
with app.app_context():
    ensure_lead_location_columns(db)
    random.seed(7)
    changed = 0
    for lead in Lead.query.filter(Lead.latitude.is_(None)).all():
        pool = CHICAGO_AREA if random.random() < 0.67 else ELSEWHERE
        city, state = random.choice(pool)
        apply_location(lead, city, state)
        changed += 1
    db.session.commit()
    print(f"Gave {changed} lead(s) a sample location.")
