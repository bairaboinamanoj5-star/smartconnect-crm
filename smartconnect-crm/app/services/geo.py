"""Offline location lookup for the Lead Map.

Leads store a city and a two-letter state. The coordinates are looked up in the
small built-in table below, so no outside geocoding service (and no customer
address) ever leaves the application. If the city is not in the table, the
lead is placed at the centre of its state and marked as approximate.
"""

US_STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

STATE_CENTERS = {
    "AL": (32.8, -86.8), "AK": (64.0, -152.0), "AZ": (34.3, -111.7), "AR": (34.9, -92.4),
    "CA": (37.2, -119.7), "CO": (39.0, -105.5), "CT": (41.6, -72.7), "DE": (39.0, -75.5),
    "DC": (38.9, -77.0), "FL": (28.6, -82.4), "GA": (32.7, -83.4), "HI": (20.8, -156.3),
    "ID": (44.4, -114.6), "IL": (40.0, -89.2), "IN": (39.9, -86.3), "IA": (42.1, -93.5),
    "KS": (38.5, -98.4), "KY": (37.5, -85.3), "LA": (31.1, -92.0), "ME": (45.3, -69.2),
    "MD": (39.0, -76.8), "MA": (42.3, -71.8), "MI": (44.3, -85.4), "MN": (46.3, -94.3),
    "MS": (32.7, -89.7), "MO": (38.4, -92.5), "MT": (47.0, -109.6), "NE": (41.5, -99.8),
    "NV": (39.3, -116.6), "NH": (43.7, -71.6), "NJ": (40.1, -74.7), "NM": (34.4, -106.1),
    "NY": (42.9, -75.5), "NC": (35.6, -79.4), "ND": (47.5, -100.5), "OH": (40.3, -82.8),
    "OK": (35.6, -97.5), "OR": (44.0, -120.5), "PA": (40.9, -77.8), "RI": (41.7, -71.5),
    "SC": (33.9, -80.9), "SD": (44.4, -100.2), "TN": (35.9, -86.4), "TX": (31.5, -99.3),
    "UT": (39.3, -111.7), "VT": (44.0, -72.7), "VA": (37.5, -78.8), "WA": (47.4, -120.5),
    "WV": (38.6, -80.6), "WI": (44.6, -89.9), "WY": (43.0, -107.5),
}

# (city, state, latitude, longitude)
_CITIES = [
    # Chicago area first, because the school and the demo shop are here
    ("Chicago", "IL", 41.8781, -87.6298), ("Naperville", "IL", 41.7508, -88.1535),
    ("Aurora", "IL", 41.7606, -88.3201), ("Joliet", "IL", 41.5250, -88.0817),
    ("Evanston", "IL", 42.0451, -87.6877), ("Schaumburg", "IL", 42.0334, -88.0834),
    ("Oak Park", "IL", 41.8850, -87.7845), ("Elgin", "IL", 42.0354, -88.2826),
    ("Waukegan", "IL", 42.3636, -87.8448), ("Cicero", "IL", 41.8456, -87.7539),
    ("University Park", "IL", 41.4442, -87.6847), ("Rockford", "IL", 42.2711, -89.0940),
    ("Peoria", "IL", 40.6936, -89.5890), ("Springfield", "IL", 39.7817, -89.6501),
    ("Champaign", "IL", 40.1164, -88.2434), ("Gary", "IN", 41.5934, -87.3464),
    ("Hammond", "IN", 41.5834, -87.5000),
    # Large US cities
    ("New York", "NY", 40.7128, -74.0060), ("Los Angeles", "CA", 34.0522, -118.2437),
    ("Houston", "TX", 29.7604, -95.3698), ("Phoenix", "AZ", 33.4484, -112.0740),
    ("Philadelphia", "PA", 39.9526, -75.1652), ("San Antonio", "TX", 29.4241, -98.4936),
    ("San Diego", "CA", 32.7157, -117.1611), ("Dallas", "TX", 32.7767, -96.7970),
    ("San Jose", "CA", 37.3382, -121.8863), ("Austin", "TX", 30.2672, -97.7431),
    ("Jacksonville", "FL", 30.3322, -81.6557), ("San Francisco", "CA", 37.7749, -122.4194),
    ("Columbus", "OH", 39.9612, -82.9988), ("Indianapolis", "IN", 39.7684, -86.1581),
    ("Fort Worth", "TX", 32.7555, -97.3308), ("Charlotte", "NC", 35.2271, -80.8431),
    ("Seattle", "WA", 47.6062, -122.3321), ("Denver", "CO", 39.7392, -104.9903),
    ("Washington", "DC", 38.9072, -77.0369), ("Boston", "MA", 42.3601, -71.0589),
    ("Nashville", "TN", 36.1627, -86.7816), ("Detroit", "MI", 42.3314, -83.0458),
    ("Oklahoma City", "OK", 35.4676, -97.5164), ("Portland", "OR", 45.5152, -122.6784),
    ("Las Vegas", "NV", 36.1699, -115.1398), ("Memphis", "TN", 35.1495, -90.0490),
    ("Louisville", "KY", 38.2527, -85.7585), ("Baltimore", "MD", 39.2904, -76.6122),
    ("Milwaukee", "WI", 43.0389, -87.9065), ("Albuquerque", "NM", 35.0844, -106.6504),
    ("Tucson", "AZ", 32.2226, -110.9747), ("Fresno", "CA", 36.7378, -119.7871),
    ("Sacramento", "CA", 38.5816, -121.4944), ("Kansas City", "MO", 39.0997, -94.5786),
    ("Atlanta", "GA", 33.7490, -84.3880), ("Miami", "FL", 25.7617, -80.1918),
    ("Omaha", "NE", 41.2565, -95.9345), ("Raleigh", "NC", 35.7796, -78.6382),
    ("Minneapolis", "MN", 44.9778, -93.2650), ("Cleveland", "OH", 41.4993, -81.6944),
    ("Tampa", "FL", 27.9506, -82.4572), ("New Orleans", "LA", 29.9511, -90.0715),
    ("Pittsburgh", "PA", 40.4406, -79.9959), ("Cincinnati", "OH", 39.1031, -84.5120),
    ("St. Louis", "MO", 38.6270, -90.1994), ("Orlando", "FL", 28.5383, -81.3792),
    ("Salt Lake City", "UT", 40.7608, -111.8910), ("Madison", "WI", 43.0731, -89.4012),
    ("Grand Rapids", "MI", 42.9634, -85.6681), ("Buffalo", "NY", 42.8864, -78.8784),
    ("Richmond", "VA", 37.5407, -77.4360), ("Honolulu", "HI", 21.3069, -157.8583),
    ("Anchorage", "AK", 61.2181, -149.9003), ("Boise", "ID", 43.6150, -116.2023),
    ("Des Moines", "IA", 41.5868, -93.6250), ("Lexington", "KY", 38.0406, -84.5037),
    ("Birmingham", "AL", 33.5186, -86.8104), ("Providence", "RI", 41.8240, -71.4128),
    ("Hartford", "CT", 41.7658, -72.6734), ("Newark", "NJ", 40.7357, -74.1724),
    ("Jersey City", "NJ", 40.7178, -74.0431),
]


def _norm(text):
    text = (text or "").strip().lower().replace(".", "")
    text = " ".join(text.split())
    if text.startswith("saint "):
        text = "st " + text[6:]
    return text


_LOOKUP = {(_norm(c), s): (lat, lng) for c, s, lat, lng in _CITIES}
_NAME_TO_CODE = {name.lower(): code for code, name in US_STATES.items()}


def normalize_state(value):
    """Accept 'IL', 'il' or 'Illinois'. Returns the two-letter code, or None."""
    text = (value or "").strip()
    if text.upper() in US_STATES:
        return text.upper()
    return _NAME_TO_CODE.get(text.lower())


def locate(city, state):
    """Return (latitude, longitude, precision) or None.

    precision is 'city' when the city is in the built-in table and 'state'
    when only the state centre could be used.
    """
    code = normalize_state(state)
    if not code:
        return None
    hit = _LOOKUP.get((_norm(city), code))
    if hit:
        return hit[0], hit[1], "city"
    lat, lng = STATE_CENTERS[code]
    return lat, lng, "state"


def apply_location(lead, city, state):
    """Set city/state/coordinates on a Lead. Returns a status string:
    'none' (nothing entered), 'invalid' (state not recognised),
    'city' (exact city pin) or 'state' (approximate pin)."""
    city = (city or "").strip()[:80] or None
    raw_state = (state or "").strip()
    code = normalize_state(raw_state)

    lead.city = city
    lead.state = code
    lead.latitude = lead.longitude = lead.location_precision = None

    if not city and not raw_state:
        return "none"
    if not code:
        return "invalid"
    lat, lng, precision = locate(city, code)
    lead.latitude, lead.longitude, lead.location_precision = lat, lng, precision
    return precision
