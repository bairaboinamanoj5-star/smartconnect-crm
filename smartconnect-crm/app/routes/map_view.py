from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
from sqlalchemy import func

from app import db
from app.models import Activity, Lead
from app.services.lead_ai import score_lead

map_bp = Blueprint("map_view", __name__, url_prefix="/map")


def _open_visible_leads():
    """Open (not Won/Lost) leads this user may see, with their Hot/Warm/Cold score."""
    query = Lead.query.filter(Lead.stage.notin_(["Won", "Lost"]))
    if not current_user.is_admin():
        query = query.filter_by(owner_id=current_user.id)
    leads = query.order_by(Lead.id).all()

    last_map = {}
    if leads:
        rows = (
            db.session.query(Activity.lead_id, func.max(Activity.activity_date))
            .filter(Activity.lead_id.in_([l.id for l in leads]))
            .group_by(Activity.lead_id)
            .all()
        )
        last_map = dict(rows)
    return [(l, score_lead(l, last_map.get(l.id))) for l in leads]


def _spread(lead_id):
    """Small fixed offset (about 1-2 km) so several leads in one city do not sit on one point."""
    dx = ((lead_id * 37) % 100) / 100 - 0.5
    dy = ((lead_id * 61) % 100) / 100 - 0.5
    return dy * 0.03, dx * 0.03


@map_bp.route("/")
@login_required
def index():
    return render_template("map.html")


@map_bp.route("/data")
@login_required
def data():
    pins = []
    cities = {}
    unlocated = 0

    for lead, sc in _open_visible_leads():
        if sc is None:
            continue
        if lead.latitude is None or lead.longitude is None:
            unlocated += 1
            continue

        dlat, dlng = _spread(lead.id)
        value = float(lead.estimated_value or 0)
        label = f"{lead.city}, {lead.state}" if lead.city else f"{lead.state} (state)"
        pins.append({
            "id": lead.id,
            "name": f"{lead.first_name} {lead.last_name}",
            "company": lead.company or "",
            "stage": lead.stage,
            "label": sc["label"],
            "points": sc["points"],
            "value": value,
            "place": label,
            "approx": lead.location_precision == "state",
            "lat": lead.latitude + dlat,
            "lng": lead.longitude + dlng,
        })

        c = cities.setdefault(label, {
            "place": label, "lat": lead.latitude, "lng": lead.longitude,
            "Hot": 0, "Warm": 0, "Cold": 0, "value": 0.0,
        })
        c[sc["label"]] += 1
        c["value"] += value

    summary = sorted(
        cities.values(), key=lambda c: (c["Hot"], c["Warm"], c["Cold"]), reverse=True
    )
    return jsonify(pins=pins, cities=summary, unlocated=unlocated)
