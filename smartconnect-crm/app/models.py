from datetime import datetime
from flask_login import UserMixin
from app import db


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.Enum("admin", "sales_rep", name="user_roles"), nullable=False, default="sales_rep")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"


class Contact(db.Model):
    __tablename__ = "contacts"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    company = db.Column(db.String(100), nullable=True)
    product_interest = db.Column(
        db.Enum("Phone", "Laptop", "Tablet", "Accessory", "Other", name="product_interest_types"),
        nullable=True,
    )
    notes = db.Column(db.Text, nullable=True)

    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    owner = db.relationship("User", backref=db.backref("contacts", lazy=True))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Contact {self.first_name} {self.last_name}>"


class Lead(db.Model):
    __tablename__ = "leads"

    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    company = db.Column(db.String(100), nullable=True)
    product_interest = db.Column(
        db.Enum("Phone", "Laptop", "Tablet", "Accessory", "Other", name="lead_product_interest_types"),
        nullable=True,
    )
    stage = db.Column(
        db.Enum("New", "Contacted", "Qualified", "Proposal Sent", "Won", "Lost", name="lead_stage_types"),
        nullable=False,
        default="New",
    )
    source = db.Column(
        db.Enum("Website", "Referral", "Walk-in", "Social Media", "Other", name="lead_source_types"),
        nullable=True,
    )
    estimated_value = db.Column(db.Numeric(10, 2), nullable=True)
    notes = db.Column(db.Text, nullable=True)

    # Where the lead is, for the Lead Map (see app/services/geo.py)
    city = db.Column(db.String(80), nullable=True)
    state = db.Column(db.String(2), nullable=True)
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    location_precision = db.Column(db.String(10), nullable=True)  # "city" or "state"

    contact_id = db.Column(db.Integer, db.ForeignKey("contacts.id"), nullable=True)
    contact = db.relationship("Contact", backref=db.backref("leads", lazy=True))

    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    owner = db.relationship("User", backref=db.backref("leads", lazy=True))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Lead {self.first_name} {self.last_name} ({self.stage})>"


class Activity(db.Model):
    __tablename__ = "activities"

    id = db.Column(db.Integer, primary_key=True)
    activity_type = db.Column(
        db.Enum("Call", "Email", "Meeting", "Note", name="activity_types"),
        nullable=False,
    )
    subject = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    activity_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    contact_id = db.Column(db.Integer, db.ForeignKey("contacts.id"), nullable=True)
    contact = db.relationship("Contact", backref=db.backref("activities", lazy=True))

    lead_id = db.Column(db.Integer, db.ForeignKey("leads.id"), nullable=True)
    lead = db.relationship("Lead", backref=db.backref("activities", lazy=True))

    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    owner = db.relationship("User", backref=db.backref("activities", lazy=True))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Activity {self.activity_type}: {self.subject}>"


class EmailTemplate(db.Model):
    __tablename__ = "email_templates"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)

    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    owner = db.relationship("User", backref=db.backref("email_templates", lazy=True))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<EmailTemplate {self.name}>"


class EmailHistory(db.Model):
    __tablename__ = "email_history"

    id = db.Column(db.Integer, primary_key=True)
    recipient_email = db.Column(db.String(150), nullable=False)
    recipient_name = db.Column(db.String(100))
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="sent")  # sent / failed
    error_message = db.Column(db.Text)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)

    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    owner = db.relationship("User", backref=db.backref("email_history", lazy=True))

    contact_id = db.Column(db.Integer, db.ForeignKey("contacts.id"), nullable=True)
    contact = db.relationship("Contact", backref=db.backref("email_history", lazy=True))

    def __repr__(self):
        return f"<EmailHistory {self.recipient_email} {self.status}>"


class AISetting(db.Model):
    """One row per user: which AI provider and models they use, and their own key (encrypted)."""
    __tablename__ = "ai_settings"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    user = db.relationship("User", backref=db.backref("ai_setting", uselist=False))

    provider = db.Column(db.String(20), nullable=False, default="gemini")
    email_model = db.Column(db.String(60), nullable=True)
    action_model = db.Column(db.String(60), nullable=True)
    api_key_enc = db.Column(db.Text, nullable=True)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<AISetting user={self.user_id} {self.provider}>"


class AIUsage(db.Model):
    """One row per AI call: who, which model, tokens and estimated cost."""
    __tablename__ = "ai_usage"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    user = db.relationship("User", backref=db.backref("ai_usage", lazy=True))

    task = db.Column(db.String(20), nullable=False)          # email / action
    provider = db.Column(db.String(20), nullable=False)
    model = db.Column(db.String(60), nullable=False)
    key_source = db.Column(db.String(10), nullable=False)    # user / server
    input_tokens = db.Column(db.Integer, nullable=False, default=0)
    output_tokens = db.Column(db.Integer, nullable=False, default=0)
    est_cost = db.Column(db.Numeric(10, 6), nullable=False, default=0)
    status = db.Column(db.String(20), nullable=False, default="ok")   # ok / rate_limit / auth / timeout / config / other
    error_message = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<AIUsage {self.provider}/{self.model} {self.status}>"