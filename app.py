"""PollRoom: full-stack polling app (Flask API + SQLite + single-page frontend).

Create a poll with 2-6 options, vote once per voter name, see live percentages.
Synthetic demo only, no accounts. AI-assisted practice project.
"""
import os
import tempfile
import sqlite3
from flask import Flask, g, jsonify, request, Response
from page import PAGE


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("POLLROOM_DB", os.path.join(tempfile.gettempdir(), "pollroom.db"))

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS polls(id INTEGER PRIMARY KEY, question TEXT NOT NULL);"
                "CREATE TABLE IF NOT EXISTS options(id INTEGER PRIMARY KEY, poll_id INTEGER NOT NULL, label TEXT NOT NULL);"
                "CREATE TABLE IF NOT EXISTS votes(poll_id INTEGER NOT NULL, voter TEXT NOT NULL, option_id INTEGER NOT NULL, PRIMARY KEY(poll_id, voter));")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def view(poll):
        opts = db().execute("SELECT id,label FROM options WHERE poll_id=? ORDER BY id", (poll["id"],)).fetchall()
        counts = {r["option_id"]: r["n"] for r in db().execute(
            "SELECT option_id, COUNT(*) n FROM votes WHERE poll_id=? GROUP BY option_id", (poll["id"],))}
        total = sum(counts.values())
        out = []
        for o in opts:
            n = counts.get(o["id"], 0)
            out.append({"id": o["id"], "label": o["label"], "votes": n,
                        "percent": round(100 * n / total, 1) if total else 0.0})
        return {"id": poll["id"], "question": poll["question"], "total": total, "options": out}

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "pollroom"})

    @app.get("/api/polls")
    def list_polls():
        return jsonify([view(p) for p in db().execute("SELECT * FROM polls ORDER BY id DESC")])

    @app.post("/api/polls")
    def create_poll():
        d = request.get_json(silent=True)
        if not isinstance(d, dict):
            return err("expected a JSON object")
        q = d["question"].strip() if isinstance(d.get("question"), str) else ""
        options = d.get("options")
        if not isinstance(options, list) or not all(isinstance(x, str) for x in options):
            return err("options must be a list of text labels")
        labels = [x.strip() for x in options if x.strip()]
        if any(len(label) > 60 for label in labels):
            return err("each option must fit in 60 characters")
        if not q or len(q) > 120:
            return err("question required (max 120 chars)")
        if len(set(labels)) != len(labels):
            return err("options must be unique")
        if not 2 <= len(labels) <= 6:
            return err("2 to 6 options required")
        cur = db().execute("INSERT INTO polls(question) VALUES (?)", (q,))
        for l in labels:
            db().execute("INSERT INTO options(poll_id,label) VALUES (?,?)", (cur.lastrowid, l))
        db().commit()
        return jsonify(view(db().execute("SELECT * FROM polls WHERE id=?", (cur.lastrowid,)).fetchone())), 201

    @app.get("/api/polls/<int:pid>")
    def get_poll(pid):
        p = db().execute("SELECT * FROM polls WHERE id=?", (pid,)).fetchone()
        return jsonify(view(p)) if p else err("not found", 404)

    @app.post("/api/polls/<int:pid>/vote")
    def vote(pid):
        # Keep the poll and its options stable until this ballot commits.
        db().execute("BEGIN IMMEDIATE")
        p = db().execute("SELECT * FROM polls WHERE id=?", (pid,)).fetchone()
        if not p:
            return err("not found", 404)
        d = request.get_json(silent=True)
        if not isinstance(d, dict):
            return err("expected a JSON object")
        voter = d["voter"].strip() if isinstance(d.get("voter"), str) else ""
        if not voter or len(voter) > 30:
            return err("voter name required (max 30 chars)")
        option_id = d.get("option_id")
        if type(option_id) is not int or not 0 < option_id < 2**63:
            return err("invalid option")
        ok = db().execute("SELECT 1 FROM options WHERE id=? AND poll_id=?", (d.get("option_id"), pid)).fetchone()
        if not ok:
            return err("invalid option")
        try:
            db().execute("INSERT INTO votes(poll_id,voter,option_id) VALUES (?,?,?)", (pid, voter.lower(), d["option_id"]))
            db().commit()
        except sqlite3.IntegrityError:
            return err("this voter already voted", 409)
        return jsonify(view(p)), 201

    @app.delete("/api/polls/<int:pid>")
    def delete(pid):
        for t in ("votes", "options"):
            db().execute(f"DELETE FROM {t} WHERE poll_id=?", (pid,))
        cur = db().execute("DELETE FROM polls WHERE id=?", (pid,))
        db().commit()
        return (jsonify({"deleted": pid}) if cur.rowcount else err("not found", 404))

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
