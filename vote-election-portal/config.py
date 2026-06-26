"""
config.py
Central configuration for the VOTE Election Results Publishing Portal.
Holds branding, color palette, file paths, and app-wide constants.
"""

import os

# ----------------------------------------------------------------------------
# Paths
# ----------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
DATA_DIR = os.path.join(BASE_DIR, "data")
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DATABASE_DIR, "election.db")
LOGO_PATH = os.path.join(ASSETS_DIR, "vote_logo.png")
CSS_PATH = os.path.join(ASSETS_DIR, "styles.css")

# ----------------------------------------------------------------------------
# Branding
# ----------------------------------------------------------------------------
APP_NAME = "VOTE"
APP_TAGLINE = "Election Results Publishing Portal"
APP_ICON = "🗳️"

# ----------------------------------------------------------------------------
# Color palette
# ----------------------------------------------------------------------------
COLOR_PRIMARY = "#D71920"      # Logo Red
COLOR_SECONDARY = "#0B3D91"    # Election Blue
COLOR_ACCENT = "#FFC107"       # Gold
COLOR_BG = "#F8FAFC"
COLOR_CARD = "#FFFFFF"
COLOR_SUCCESS = "#16A34A"
COLOR_WARNING = "#F59E0B"
COLOR_DANGER = "#DC2626"
COLOR_TEXT_DARK = "#0F172A"
COLOR_TEXT_MUTED = "#64748B"

PARTY_COLORS = {
    "Bharat Nirman Party": "#D71920",
    "Janata Pragati Dal": "#0B3D91",
    "Loktantrik Morcha": "#16A34A",
    "Samyukta Vikas Sangh": "#FFC107",
    "Rashtriya Ekta Front": "#7C3AED",
    "Independent": "#64748B",
}

# ----------------------------------------------------------------------------
# Demo authentication
# NOTE: This is a sample/demo credential set for local evaluation only.
# Replace with a real identity provider before any production use.
# ----------------------------------------------------------------------------
DEMO_USERS = {
    "admin":     {"password": "admin123",     "role": "Admin"},
    "officer":   {"password": "officer123",   "role": "Returning Officer"},
    "observer":  {"password": "observer123",  "role": "Observer"},
    "public":    {"password": "public123",    "role": "Public User"},
}

ROLE_PERMISSIONS = {
    "Admin": {"can_edit": True, "can_upload": True, "can_manage_users": True},
    "Returning Officer": {"can_edit": True, "can_upload": True, "can_manage_users": False},
    "Observer": {"can_edit": False, "can_upload": False, "can_manage_users": False},
    "Public User": {"can_edit": False, "can_upload": False, "can_manage_users": False},
}

# ----------------------------------------------------------------------------
# Election sample-data parameters
# ----------------------------------------------------------------------------
CURRENT_ELECTION_YEAR = 2026
PREVIOUS_ELECTION_YEAR = 2021
TOTAL_ROUNDS = 12
AUTO_REFRESH_SECONDS = 5

# This is entirely fictional sample data generated for demonstration purposes.
# State -> approx lat/lon of capital, used for the map module, and a list of districts.
STATES = {
    "Uttar Pradesh":   {"lat": 26.8467, "lon": 80.9462, "districts": ["Lucknow", "Kanpur", "Varanasi", "Agra"]},
    "Maharashtra":     {"lat": 19.7515, "lon": 75.7139, "districts": ["Mumbai", "Pune", "Nagpur", "Nashik"]},
    "Bihar":           {"lat": 25.0961, "lon": 85.3131, "districts": ["Patna", "Gaya", "Bhagalpur", "Muzaffarpur"]},
    "West Bengal":     {"lat": 22.9868, "lon": 87.8550, "districts": ["Kolkata", "Howrah", "Darjeeling", "Asansol"]},
    "Tamil Nadu":      {"lat": 11.1271, "lon": 78.6569, "districts": ["Chennai", "Coimbatore", "Madurai", "Salem"]},
    "Karnataka":       {"lat": 15.3173, "lon": 75.7139, "districts": ["Bengaluru", "Mysuru", "Hubballi", "Belagavi"]},
    "Gujarat":         {"lat": 22.2587, "lon": 71.1924, "districts": ["Ahmedabad", "Surat", "Vadodara", "Rajkot"]},
    "Rajasthan":       {"lat": 27.0238, "lon": 74.2179, "districts": ["Jaipur", "Jodhpur", "Udaipur", "Kota"]},
}

PARTIES = list(PARTY_COLORS.keys())

CONSTITUENCIES_PER_DISTRICT = 2
CANDIDATES_PER_CONSTITUENCY = 4
