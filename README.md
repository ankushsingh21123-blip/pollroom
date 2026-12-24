# PollRoom

Full-stack polling app: Flask API + SQLite + single-page frontend. Create a poll with 2-6 options, vote once per voter name, see live percentages.

AI-assisted practice project with synthetic data only. Built for a full-stack internship application.

API: `GET /api/health`, `GET/POST /api/polls`, `GET/DELETE /api/polls/<id>`, `POST /api/polls/<id>/vote`.

Run tests: `pip install flask pytest && pytest -q` (9 tests).

## Try it

[Open the public demo](https://pollroom-one.vercel.app/). Use fictional records only. Create a poll with two choices, then vote using a fictional name. Option labels have a 60-character limit. The server rejects longer labels so two different options cannot appear identical after truncation.

With Flask, Python Playwright and Google Chrome installed, run `python check_browser.py` from the project directory. It uses a temporary database at each of three screen widths and checks that entering a new draft during a save preserves the new text.
