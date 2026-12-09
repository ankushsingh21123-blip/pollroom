# PollRoom

Full-stack polling app: Flask API + SQLite + single-page frontend. Create a poll with 2-6 options, vote once per voter name, see live percentages.

AI-assisted practice project with synthetic data only. Built for a full-stack internship application.

API: `GET /api/health`, `GET/POST /api/polls`, `GET/DELETE /api/polls/<id>`, `POST /api/polls/<id>/vote`.

Run tests: `pip install flask pytest && pytest -q` (7 tests).
