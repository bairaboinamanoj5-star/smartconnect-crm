from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from app.config import Config

db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.contacts import contacts_bp
    from app.routes.leads import leads_bp
    from app.routes.activities import activities_bp
    from app.routes.email_templates import email_templates_bp
    from app.routes.ai_email import ai_email_bp
    from app.routes.data_io import data_io_bp
    from app.routes.ai_settings import ai_settings_bp
    from app.routes.users import users_bp
    from app.routes.health import health_bp  # NEW
    from app.routes.map_view import map_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(contacts_bp)
    app.register_blueprint(leads_bp)
    app.register_blueprint(activities_bp)
    app.register_blueprint(email_templates_bp)
    app.register_blueprint(ai_email_bp)
    app.register_blueprint(data_io_bp)
    app.register_blueprint(ai_settings_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(health_bp)  # NEW
    app.register_blueprint(map_bp)

    # Make sure an existing database has the Lead Map columns before any request is served.
    with app.app_context():
        try:
            from app.schema import ensure_lead_location_columns
            ensure_lead_location_columns(db)
        except Exception as exc:  # database not reachable yet, or table not created yet
            app.logger.warning("Lead Map column check skipped: %s", exc)

    return app