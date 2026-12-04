from app import serializers


class Client:
    def browse_page(self, endpoint, kind, page):
        return {"items": [], "page": page, "has_more": page < 3}


def test_browse_returns_one_page(client, monkeypatch):
    monkeypatch.setattr("app.routers.browse.get_client", lambda: Client())
    monkeypatch.setattr(serializers, "song", lambda item: {})

    r = client.get("/browse/popular-songs", params={"page": 2})

    assert r.status_code == 200
    assert r.json() == {
        "kind": "popular-songs",
        "page": 2,
        "has_more": True,
        "items": [],
    }


def test_browse_kinds_are_listed(client):
    r = client.get("/browse")

    assert r.status_code == 200
    assert "popular-songs" in r.json()["items"]


def test_unknown_kind_is_not_found(client):
    r = client.get("/browse/nonsense")

    assert r.status_code == 404
    assert r.json()["error"]["code"] == "not_found"


def test_page_zero_is_rejected(client):
    r = client.get("/browse/popular-songs", params={"page": 0})

    assert r.status_code == 422
    assert r.json()["error"]["code"] == "invalid_request"