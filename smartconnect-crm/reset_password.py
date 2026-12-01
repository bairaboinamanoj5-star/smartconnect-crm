"""Set a new password (and optionally the admin role) for one user.

Run from the project folder with DATABASE_URL set to the database you want to change.
The password is typed on your screen and is never written to a file.
"""
import getpass
from urllib.parse import urlsplit

from app import create_app, db, bcrypt
from app.models import User

app = create_app()
with app.app_context():
    url = app.config["SQLALCHEMY_DATABASE_URI"]
    print("Database host:", urlsplit(url).hostname)
    users = User.query.order_by(User.id).all()
    print("\nUsers in this database:")
    for u in users:
        print(f"  {u.id}: {u.email}  ({u.role})")

    email = input("\nEmail of the user to change: ").strip().lower()
    user = User.query.filter_by(email=email).first()
    if not user:
        raise SystemExit("No user with that email. Nothing changed.")

    if input(f"Change the password for {user.email}? (y/N) ").strip().lower() != "y":
        raise SystemExit("Cancelled. Nothing changed.")

    pw1 = getpass.getpass("New password: ")
    pw2 = getpass.getpass("Type it again: ")
    if not pw1 or pw1 != pw2:
        raise SystemExit("Passwords were empty or did not match. Nothing changed.")

    user.password_hash = bcrypt.generate_password_hash(pw1).decode("utf-8")
    if user.role != "admin" and input("Make this user an admin? (y/N) ").strip().lower() == "y":
        user.role = "admin"
    db.session.commit()
    print("Done. Password updated for", user.email, "- role:", user.role)
