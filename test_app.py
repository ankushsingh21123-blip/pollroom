import pytest
from app import create_app


@pytest.fixture
def c(tmp_path):
    return create_app(str(tmp_path / "t.db")).test_client()


def mk(c, q="Tea or coffee?", opts=("Tea", "Coffee")):
    return c.post("/api/polls", json={"question": q, "options": list(opts)})


def test_health_and_page(c):
    assert c.get("/api/health").json["service"] == "pollroom"
    assert b"PollRoom" in c.get("/").data


def test_create_and_get(c):
    r = mk(c)
    assert r.status_code == 201 and r.json["total"] == 0
    assert len(c.get(f"/api/polls/{r.json['id']}").json["options"]) == 2


def test_create_validation(c):
    assert mk(c, "", ("a", "b")).status_code == 400
    assert mk(c, "q", ("only",)).status_code == 400
    assert mk(c, "q", ("a", "a")).status_code == 400
    assert mk(c, "q", tuple("abcdefg")).status_code == 400


def test_vote_percentages(c):
    p = mk(c).json
    a, b = p["options"][0]["id"], p["options"][1]["id"]
    c.post(f"/api/polls/{p['id']}/vote", json={"voter": "x", "option_id": a})
    c.post(f"/api/polls/{p['id']}/vote", json={"voter": "y", "option_id": a})
    r = c.post(f"/api/polls/{p['id']}/vote", json={"voter": "z", "option_id": b})
    assert r.json["total"] == 3
    assert r.json["options"][0]["percent"] == 66.7 and r.json["options"][1]["percent"] == 33.3


def test_duplicate_voter_case_insensitive(c):
    p = mk(c).json
    o = p["options"][0]["id"]
    assert c.post(f"/api/polls/{p['id']}/vote", json={"voter": "Sam", "option_id": o}).status_code == 201
    assert c.post(f"/api/polls/{p['id']}/vote", json={"voter": "sam", "option_id": o}).status_code == 409


def test_invalid_vote(c):
    p = mk(c).json
    assert c.post(f"/api/polls/{p['id']}/vote", json={"voter": "a", "option_id": 999}).status_code == 400
    assert c.post(f"/api/polls/{p['id']}/vote", json={"voter": "", "option_id": 1}).status_code == 400
    assert c.post("/api/polls/999/vote", json={"voter": "a", "option_id": 1}).status_code == 404


def test_delete(c):
    p = mk(c).json
    assert c.delete(f"/api/polls/{p['id']}").status_code == 200
    assert c.get(f"/api/polls/{p['id']}").status_code == 404
    assert c.delete(f"/api/polls/{p['id']}").status_code == 404


def test_poll_labels_are_never_silently_rewritten(c):
    for options in ["abc", [None, "yes"], ["a" * 60 + "1", "a" * 60 + "2"]]:
        r = c.post("/api/polls", json={"question": "Which one?", "options": options})
        assert r.status_code == 400
    assert c.get("/api/polls").get_json() == []


def test_vote_needs_a_real_option_id(c):
    pid = mk(c).get_json()["id"]
    for invalid in [True, 2**80, [], None]:
        assert c.post(f"/api/polls/{pid}/vote", json={"option_id": invalid, "voter": "sample"}).status_code == 400
