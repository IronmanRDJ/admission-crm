# CampusConnect — Engineering College Admission CRM

A portfolio-grade demonstration CRM for an engineering college admission office. It supports enquiry capture, lead pipeline tracking, counsellor assignment, follow-up scheduling, activity history, dashboard summaries and CSV export.


## Features

- Dashboard with enquiry totals, active pipeline, admitted count, conversion percentage, due follow-ups and course interest.
- Student enquiry management: create, search, filter, view and edit.
- Admission pipeline: New Enquiry → Contacted → Interested → Application Started → Documents Pending → Verified → Admitted (plus Not Interested).
- Follow-up scheduling by call, WhatsApp, email or in-person counselling; mark follow-ups complete.
- Lead activity history.
- CSV export for reporting.
- Session-based login and password hashing.
- Responsive Bootstrap interface and Dockerfile.

## Technology

Python 3.10+, Flask, SQLite, Bootstrap 5, Jinja templates, Werkzeug password hashing, pytest and Docker.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app/main.py
```

Open http://127.0.0.1:5000.

**Demo credentials:** `admin` / `ChangeMe123!`

Change the demo password and set a strong `SECRET_KEY` before exposing the app to any network. The default database is created as `admissions.db` in the project root and is excluded from Git.

## Run tests

```bash
pytest -q
```

## Run with Docker

```bash
docker build -t campusconnect-admission-crm .
docker run --rm -p 5000:5000 -e SECRET_KEY='replace-this-secret' campusconnect-admission-crm
```

## Project structure

```text
admission-crm/
├── app/
│   ├── main.py              # Flask routes, persistence and application logic
│   ├── templates/           # Jinja pages
│   └── static/style.css     # Responsive styling
├── tests/test_smoke.py
├── .env.example
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```
