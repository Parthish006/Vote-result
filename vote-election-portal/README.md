# 🗳️ VOTE — Election Results Publishing Portal

A premium, government-style election results dashboard built with **Streamlit**.
This project ships with **fully fictional, randomly generated sample data**
(states, districts, constituencies, parties, candidates, and votes) so it can
be explored immediately without any real election data.

> ⚠️ **Important:** All data in this project — party names, candidate names,
> vote counts, etc. — is synthetic and generated for demonstration purposes
> only. It does not represent any real election, organization, or individual.
> The included VOTE logo is a placeholder generated for this demo; swap in
> your own branding at `assets/vote_logo.png` if needed.

---

## ✨ Features

- **Home dashboard** with animated KPI cards and a live snapshot
- **Live Results** — search, filter, sort, paginate, export, simulated auto-refresh
- **Analytics** — pie/donut, bar, treemap, sunburst, line/area trend, radar charts (Plotly)
- **Interactive Map** — state-level drill-down (works fully offline, no external geojson)
- **Historical Comparison** — seat gain/loss, vote swing, turnout & margin comparison vs. the previous election
- **Candidate Profiles** — searchable, with assets/liabilities/criminal-case fields and performance charts
- **News & AI Insights** — news ticker, press releases, and rule-based highlight generation
- **Reports** — overall / state / district / party reports, exportable as CSV, Excel, and PDF
- **Admin Dashboard** — password-protected: upload CSV/Excel/JSON, edit results, manage candidates, reset DB, view logs
- **Role-based auth** — Admin, Returning Officer, Observer, Public User (demo credentials below)
- Glassmorphism cards, gradient theming, light/dark toggle, custom CSS (Poppins font)

## 🧰 Tech stack

Python · Streamlit · Pandas · NumPy · Plotly · SQLite · OpenPyXL · fpdf2 · Pillow

## 📁 Project structure

```text
vote-election-portal/
├── app.py                 # Main entry point (Home)
├── config.py               # Branding, colors, sample-data parameters
├── database.py             # SQLite schema, sample data generation, queries
├── auth.py                  # Session-based role auth
├── utils.py                 # Export helpers, KPI cards, AI insights, UI components
├── requirements.txt
├── assets/
│   ├── vote_logo.png        # Placeholder logo (replace with your own)
│   └── styles.css
├── data/                    # Exported sample CSVs (for reference / re-import)
├── pages/
│   ├── 1_Live_Results.py
│   ├── 2_Analytics.py
│   ├── 3_Historical.py
│   ├── 4_Map.py
│   ├── 5_Candidates.py
│   ├── 6_Reports.py
│   ├── 7_News_and_Insights.py
│   └── 8_Admin.py
└── database/
    └── election.db          # Created automatically on first run
```

## 🚀 Setup & run

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The SQLite database and sample data are generated automatically on first run
(`database/election.db`). To force-regenerate, delete that file or use
**Admin → Reset Database** inside the app.

## 🔐 Demo accounts

| Username  | Password     | Role               |
|-----------|--------------|--------------------|
| admin     | admin123     | Admin              |
| officer   | officer123   | Returning Officer  |
| observer  | observer123  | Observer           |
| public    | public123    | Public User        |

These are hardcoded in `config.py` for demo purposes only — replace with a
real identity provider and hashed credentials before deploying anywhere
beyond a local demo.

## 📤 Bulk data upload (Admin)

CSV / Excel / JSON uploads should include these columns:
`state, district, constituency_name, candidate_name, party, votes`

## 📝 Notes & known limitations

- The map uses approximate state-capital coordinates with Plotly `scatter_geo`
  so it renders without needing an internet connection or external GeoJSON.
  Swap in a proper India states GeoJSON + `px.choropleth` for cartographic
  boundaries if you have one available.
- "Live" updates are simulated by randomly incrementing vote counts — there
  is no real external data feed.
- PDF export uses `fpdf2` and is capped at the first 500 rows / 8 columns per
  report to keep generated PDFs a reasonable size.
