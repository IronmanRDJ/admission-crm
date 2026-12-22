# CampusConnect — Engineering College Admission CRM

A portfolio-grade demonstration CRM for an engineering college admission office. It supports enquiry capture, lead pipeline tracking, counsellor assignment, follow-up scheduling, activity history, dashboard summaries and CSV export.

> **Demo project notice:** This repository is an independently developed portfolio demonstration. It is not represented as a deployed system for a real college. All seeded student records use fictional names and reserved `.test` email addresses. Do not enter real student information into this demo deployment.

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

## Suggested next enhancements

1. Add separate Admin, Admission Officer and Counsellor permissions with per-user lead ownership.
2. Add secure document upload with file type/size validation and private object storage.
3. Add configurable academic years, intake capacity, programme eligibility and application checklist.
4. Add email/SMS/WhatsApp integration through approved providers and consent management.
5. Add PostgreSQL migrations, CSRF protection, rate limiting, audit retention and deployment secrets management.
6. Add role-aware reporting, pagination and automated reminders.

## Security and privacy notes

This is an MVP suitable for local demonstration, not production deployment with real applicant data. Before real use, implement CSRF protection, secure cookie settings, login rate limiting, password reset, robust role-based authorization, audit controls, encrypted transport, backups, retention/deletion workflows and a privacy notice/consent process. Review applicable Indian data-protection requirements and the college's policies before processing applicant information.

## License

MIT — see [LICENSE](LICENSE).
