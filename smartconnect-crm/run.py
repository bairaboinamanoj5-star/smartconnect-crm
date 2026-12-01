import os
from app import create_app, db
from app.schema import ensure_lead_location_columns

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # creates tables from models.py if they don't exist yet
        ensure_lead_location_columns(db)  # adds the Lead Map columns to an existing leads table
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)