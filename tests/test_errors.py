from radiojavanapi.exceptions import ClientTimeoutError, InvalidMediaId


def envelope(r):
    return r.json()["error"]


def test_unknown_path_uses_the_envelope(client):
    r = client.get("/no-such-route")

    assert r.status_code == 404
    assert envelope(r)["code"] == "not_found"


def test_missing_query_parameter_uses_the_envelope(client):
    r = client.get("/search")

    assert r.status_code == 422
    assert envelope(r)["code"] == "invalid_request"


def test_timeout_is_a_gateway_timeout(client, monkeypatch):
    def boom(*args, **kwargs):
        raise ClientTimeoutError("slow")

    monkeypatch.setattr("app.routers.media.get_client", lambda: type("C", (), {"get_song_by_id": boom})())

    r = client.get("/songs/1")

    assert r.status_code == 504
    assert envelope(r)["code"] == "upstream_timeout"


def test_invalid_media_id_is_not_found(client, monkeypatch):
    def boom(*args, **kwargs):
        raise InvalidMediaId("nope")

    monkeypatch.setattr("app.routers.media.get_client", lambda: type("C", (), {"get_song_by_id": boom})())

    r = client.get("/songs/1")

    assert r.status_code == 404
    assert envelope(r)["code"] == "media_not_found"


def test_upstream_body_is_never_echoed(client, monkeypatch):
    def boom(*args, **kwargs):
        raise ClientTimeoutError("secret internal detail")

    monkeypatch.setattr("app.routers.media.get_client", lambda: type("C", (), {"get_song_by_id": boom})())

    r = client.get("/songs/1")

    assert "secret internal detail" not in r.text