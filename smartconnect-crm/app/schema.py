from sqlalchemy import inspect, text

# Columns added after the first release. db.create_all() only creates missing
# tables, so these are added to an existing "leads" table when the app starts.
LEAD_COLUMNS = {
    "city": "VARCHAR(80) NULL",
    "state": "VARCHAR(2) NULL",
    "latitude": "DOUBLE NULL",
    "longitude": "DOUBLE NULL",
    "location_precision": "VARCHAR(10) NULL",
}


def ensure_lead_location_columns(db):
    """Add the Lead Map columns to an existing leads table. Safe to run repeatedly."""
    inspector = inspect(db.engine)
    if "leads" not in inspector.get_table_names():
        return []
    existing = {c["name"] for c in inspector.get_columns("leads")}
    added = []
    with db.engine.begin() as conn:
        for name, ddl in LEAD_COLUMNS.items():
            if name not in existing:
                conn.execute(text(f"ALTER TABLE leads ADD COLUMN {name} {ddl}"))
                added.append(name)
    return added
