"""
database.py
SQLite layer for the VOTE Election Results Publishing Portal.

Everything in this file produces and serves FICTIONAL, randomly generated
sample data for demonstration purposes only. No real election, party,
or candidate information is used or implied.
"""

import os
import sqlite3
import random
import datetime as dt

import pandas as pd

from config import (
    DB_PATH, DATABASE_DIR, STATES, PARTIES, PARTY_COLORS,
    CONSTITUENCIES_PER_DISTRICT, CANDIDATES_PER_CONSTITUENCY,
    CURRENT_ELECTION_YEAR, PREVIOUS_ELECTION_YEAR, TOTAL_ROUNDS,
)

FIRST_NAMES = [
    "Aarav", "Vihaan", "Ishaan", "Aditi", "Priya", "Rohan", "Kavya", "Arjun",
    "Sneha", "Karthik", "Meera", "Devika", "Rajesh", "Suresh", "Anjali",
    "Vikram", "Pooja", "Sanjay", "Lakshmi", "Nitin", "Divya", "Manoj",
    "Geeta", "Ramesh", "Sunita", "Ajay", "Neha", "Amitabh", "Shalini", "Gopal",
]
LAST_NAMES = [
    "Sharma", "Verma", "Iyer", "Reddy", "Nair", "Patel", "Singh", "Gupta",
    "Joshi", "Mehta", "Rao", "Pillai", "Chauhan", "Desai", "Kulkarni",
    "Bhatt", "Choudhary", "Menon", "Saxena", "Agarwal",
]

EDUCATION_LEVELS = [
    "12th Pass", "Graduate", "Post Graduate", "Doctorate", "Diploma Holder", "Law Graduate",
]


def _random_name(used_names):
    while True:
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        if name not in used_names:
            used_names.add(name)
            return name


def get_connection():
    os.makedirs(DATABASE_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all tables if they do not already exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS constituencies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            year INTEGER NOT NULL,
            state TEXT NOT NULL,
            district TEXT NOT NULL,
            constituency_name TEXT NOT NULL,
            total_electors INTEGER NOT NULL,
            total_votes_polled INTEGER NOT NULL DEFAULT 0,
            nota_votes INTEGER NOT NULL DEFAULT 0,
            rejected_votes INTEGER NOT NULL DEFAULT 0,
            round_number INTEGER NOT NULL DEFAULT 0,
            result_status TEXT NOT NULL DEFAULT 'Counting Ongoing'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            constituency_id INTEGER NOT NULL,
            year INTEGER NOT NULL,
            name TEXT NOT NULL,
            party TEXT NOT NULL,
            age INTEGER NOT NULL,
            education TEXT NOT NULL,
            assets_lakhs REAL NOT NULL,
            liabilities_lakhs REAL NOT NULL,
            criminal_cases INTEGER NOT NULL DEFAULT 0,
            votes INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (constituency_id) REFERENCES constituencies (id)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            headline TEXT NOT NULL,
            body TEXT,
            news_type TEXT NOT NULL DEFAULT 'Update',
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            action TEXT,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def _generate_constituencies_and_candidates(conn, year, lean_bias=None):
    """
    Populate constituencies + candidates for a given election year.
    lean_bias: optional dict {party: extra_weight} to make one year's
    results differ from another (used so current vs previous look distinct).
    """
    cur = conn.cursor()
    used_names = set()
    lean_bias = lean_bias or {}

    for state, meta in STATES.items():
        for district in meta["districts"]:
            for c_idx in range(1, CONSTITUENCIES_PER_DISTRICT + 1):
                constituency_name = f"{district} - {c_idx}"
                total_electors = random.randint(800_000, 1_800_000)
                turnout_pct = random.uniform(0.55, 0.82)
                total_votes_polled = int(total_electors * turnout_pct)
                nota_votes = int(total_votes_polled * random.uniform(0.002, 0.015))
                rejected_votes = int(total_votes_polled * random.uniform(0.001, 0.01))
                round_number = random.randint(1, TOTAL_ROUNDS)
                status = random.choices(
                    ["Result Declared", "Counting Ongoing"], weights=[0.7, 0.3]
                )[0]

                cur.execute(
                    """INSERT INTO constituencies
                       (year, state, district, constituency_name, total_electors,
                        total_votes_polled, nota_votes, rejected_votes, round_number, result_status)
                       VALUES (?,?,?,?,?,?,?,?,?,?)""",
                    (year, state, district, constituency_name, total_electors,
                     total_votes_polled, nota_votes, rejected_votes, round_number, status),
                )
                constituency_id = cur.lastrowid

                # Distribute votes among candidates
                contestable_votes = total_votes_polled - nota_votes - rejected_votes
                n_candidates = CANDIDATES_PER_CONSTITUENCY
                weights = []
                chosen_parties = random.sample(PARTIES[:-1], min(n_candidates - 1, len(PARTIES) - 1))
                chosen_parties.append("Independent")
                random.shuffle(chosen_parties)

                for party in chosen_parties:
                    base_weight = random.uniform(0.5, 1.0)
                    base_weight *= lean_bias.get(party, 1.0)
                    weights.append(base_weight)

                total_weight = sum(weights)
                vote_shares = [w / total_weight for w in weights]
                votes_allocated = [int(contestable_votes * s) for s in vote_shares]
                # Adjust rounding drift onto the top candidate
                drift = contestable_votes - sum(votes_allocated)
                votes_allocated[0] += drift

                for party, votes in zip(chosen_parties, votes_allocated):
                    name = _random_name(used_names)
                    age = random.randint(28, 72)
                    education = random.choice(EDUCATION_LEVELS)
                    assets = round(random.uniform(20, 950), 1)
                    liabilities = round(random.uniform(0, assets * 0.4), 1)
                    criminal_cases = random.choices([0, 1, 2, 3], weights=[0.75, 0.13, 0.08, 0.04])[0]

                    cur.execute(
                        """INSERT INTO candidates
                           (constituency_id, year, name, party, age, education,
                            assets_lakhs, liabilities_lakhs, criminal_cases, votes)
                           VALUES (?,?,?,?,?,?,?,?,?,?)""",
                        (constituency_id, year, name, party, age, education,
                         assets, liabilities, criminal_cases, votes),
                    )
    conn.commit()


def _generate_news(conn):
    cur = conn.cursor()
    sample_news = [
        ("Counting begins across all constituencies", "Update"),
        ("Election Commission confirms smooth conduct of polls", "Press Release"),
        ("Early trends show close contests in several districts", "Update"),
        ("Security tightened around counting centres", "Notification"),
        ("Voter turnout figures finalised for this phase", "Press Release"),
    ]
    now = dt.datetime.now()
    for i, (headline, news_type) in enumerate(sample_news):
        cur.execute(
            "INSERT INTO news (headline, body, news_type, created_at) VALUES (?,?,?,?)",
            (headline, f"{headline}. Further updates will follow as counting progresses.",
             news_type, (now - dt.timedelta(minutes=i * 17)).isoformat()),
        )
    conn.commit()


def is_initialized():
    if not os.path.exists(DB_PATH):
        return False
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*) AS c FROM constituencies")
        count = cur.fetchone()["c"]
    except sqlite3.OperationalError:
        count = 0
    conn.close()
    return count > 0


def generate_sample_data(seed=42, force=False):
    """Wipe and regenerate the full fictional sample dataset."""
    if is_initialized() and not force:
        return

    random.seed(seed)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM constituencies")
    cur.execute("DELETE FROM candidates")
    cur.execute("DELETE FROM news")
    conn.commit()

    # Current year: no strong bias. Previous year: bias toward a different party
    # so the historical-comparison module has something interesting to show.
    _generate_constituencies_and_candidates(conn, CURRENT_ELECTION_YEAR, lean_bias={
        "Bharat Nirman Party": 1.15,
        "Janata Pragati Dal": 0.95,
    })
    _generate_constituencies_and_candidates(conn, PREVIOUS_ELECTION_YEAR, lean_bias={
        "Bharat Nirman Party": 0.85,
        "Janata Pragati Dal": 1.2,
    })
    _generate_news(conn)
    conn.close()


def reset_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()
    generate_sample_data(force=True)


# ----------------------------------------------------------------------------
# Query helpers (return pandas DataFrames for easy use in Streamlit pages)
# ----------------------------------------------------------------------------

def get_results_df(year=CURRENT_ELECTION_YEAR):
    conn = get_connection()
    query = """
        SELECT c.id AS constituency_id, c.state, c.district, c.constituency_name,
               c.total_electors, c.total_votes_polled, c.nota_votes, c.rejected_votes,
               c.round_number, c.result_status,
               cand.id AS candidate_id, cand.name AS candidate_name, cand.party,
               cand.votes, cand.age, cand.education, cand.assets_lakhs,
               cand.liabilities_lakhs, cand.criminal_cases
        FROM constituencies c
        JOIN candidates cand ON cand.constituency_id = c.id
        WHERE c.year = ?
        ORDER BY c.state, c.district, c.constituency_name, cand.votes DESC
    """
    df = pd.read_sql_query(query, conn, params=(year,))
    conn.close()
    if df.empty:
        return df

    df["rank"] = df.groupby("constituency_id")["votes"].rank(ascending=False, method="first").astype(int)
    totals = df.groupby("constituency_id")["votes"].transform("sum")
    df["winning_pct"] = (df["votes"] / totals.replace(0, 1) * 100).round(2)

    leader = df[df["rank"] == 1].set_index("constituency_id")["votes"]
    runner_up = df[df["rank"] == 2].set_index("constituency_id")["votes"]
    margin = (leader - runner_up).fillna(leader).to_dict()
    df["lead_margin"] = df["constituency_id"].map(margin)
    df.loc[df["rank"] != 1, "lead_margin"] = 0
    return df


def get_constituency_summary_df(year=CURRENT_ELECTION_YEAR):
    """One row per constituency, with the winner/leader highlighted."""
    df = get_results_df(year)
    if df.empty:
        return df
    winners = df[df["rank"] == 1].copy()
    return winners


def get_candidates_df(year=CURRENT_ELECTION_YEAR):
    df = get_results_df(year)
    return df


def get_historical_df():
    current = get_constituency_summary_df(CURRENT_ELECTION_YEAR)
    previous = get_constituency_summary_df(PREVIOUS_ELECTION_YEAR)
    return current, previous


def get_kpis(year=CURRENT_ELECTION_YEAR):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS c FROM constituencies WHERE year=?", (year,))
    total_constituencies = cur.fetchone()["c"]

    cur.execute("SELECT COUNT(*) AS c FROM constituencies WHERE year=? AND result_status='Result Declared'",
                (year,))
    declared = cur.fetchone()["c"]

    cur.execute("SELECT SUM(total_votes_polled) AS s, SUM(total_electors) AS e, "
                "SUM(nota_votes) AS n, SUM(rejected_votes) AS r FROM constituencies WHERE year=?", (year,))
    row = cur.fetchone()
    total_votes = row["s"] or 0
    total_electors = row["e"] or 1
    nota = row["n"] or 0
    rejected = row["r"] or 0

    cur.execute("SELECT COUNT(*) AS c FROM candidates WHERE year=?", (year,))
    total_candidates = cur.fetchone()["c"]

    conn.close()

    turnout_pct = round((total_votes / total_electors) * 100, 2) if total_electors else 0
    counting_pct = round((declared / total_constituencies) * 100, 1) if total_constituencies else 0

    return {
        "total_constituencies": total_constituencies,
        "counting_completed": declared,
        "counting_ongoing": total_constituencies - declared,
        "counting_pct": counting_pct,
        "total_votes_polled": total_votes,
        "voter_turnout_pct": turnout_pct,
        "total_candidates": total_candidates,
        "winning_candidates": declared,
        "nota_votes": nota,
        "rejected_votes": rejected,
    }


def simulate_live_update(year=CURRENT_ELECTION_YEAR, n_updates=15):
    """Randomly bumps vote counts for a handful of candidates to mimic a live feed."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM candidates WHERE year=?", (year,))
    ids = [r["id"] for r in cur.fetchall()]
    if not ids:
        conn.close()
        return
    sample_ids = random.sample(ids, min(n_updates, len(ids)))
    for cid in sample_ids:
        bump = random.randint(50, 1500)
        cur.execute("UPDATE candidates SET votes = votes + ? WHERE id=?", (bump, cid))
    conn.commit()
    conn.close()


def get_news_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM news ORDER BY created_at DESC", conn)
    conn.close()
    return df


def add_news(headline, body, news_type="Update"):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO news (headline, body, news_type, created_at) VALUES (?,?,?,?)",
        (headline, body, news_type, dt.datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def add_log(username, action):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO logs (username, action, created_at) VALUES (?,?,?)",
        (username, action, dt.datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()


def get_logs_df():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM logs ORDER BY created_at DESC", conn)
    conn.close()
    return df


def add_candidate(constituency_id, name, party, age, education, assets, liabilities, criminal_cases, votes, year):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO candidates
           (constituency_id, year, name, party, age, education,
            assets_lakhs, liabilities_lakhs, criminal_cases, votes)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (constituency_id, year, name, party, age, education, assets, liabilities, criminal_cases, votes),
    )
    conn.commit()
    conn.close()


def delete_candidate(candidate_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM candidates WHERE id=?", (candidate_id,))
    conn.commit()
    conn.close()


def update_candidate_votes(candidate_id, votes):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE candidates SET votes=? WHERE id=?", (votes, candidate_id))
    conn.commit()
    conn.close()


def get_all_constituencies_df(year=CURRENT_ELECTION_YEAR):
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM constituencies WHERE year=?", conn, params=(year,))
    conn.close()
    return df


def import_results_dataframe(df, year=CURRENT_ELECTION_YEAR):
    """
    Admin bulk-upload helper. Expects columns:
    state, district, constituency_name, candidate_name, party, votes
    Creates constituencies/candidates as needed.
    """
    conn = get_connection()
    cur = conn.cursor()
    required_cols = {"state", "district", "constituency_name", "candidate_name", "party", "votes"}
    missing = required_cols - set(c.lower() for c in df.columns)
    if missing:
        conn.close()
        raise ValueError(f"Uploaded file is missing required columns: {sorted(missing)}")

    df.columns = [c.lower() for c in df.columns]
    grouped = df.groupby(["state", "district", "constituency_name"])
    for (state, district, constituency_name), group in grouped:
        cur.execute(
            "SELECT id FROM constituencies WHERE year=? AND state=? AND district=? AND constituency_name=?",
            (year, state, district, constituency_name),
        )
        row = cur.fetchone()
        if row:
            constituency_id = row["id"]
        else:
            total_votes = int(group["votes"].sum())
            cur.execute(
                """INSERT INTO constituencies
                   (year, state, district, constituency_name, total_electors,
                    total_votes_polled, nota_votes, rejected_votes, round_number, result_status)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (year, state, district, constituency_name, int(total_votes * 1.4),
                 total_votes, 0, 0, 1, "Result Declared"),
            )
            constituency_id = cur.lastrowid

        for _, r in group.iterrows():
            cur.execute(
                """INSERT INTO candidates
                   (constituency_id, year, name, party, age, education,
                    assets_lakhs, liabilities_lakhs, criminal_cases, votes)
                   VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (constituency_id, year, r["candidate_name"], r["party"], 0, "Not Provided",
                 0.0, 0.0, 0, int(r["votes"])),
            )
    conn.commit()
    conn.close()
