from app import serializers


def fake_song(**overrides):
    fields = dict(
        id=1, title="A Song", permlink="a-song", created_at="2026-01-01",
        likes=1, dislikes=0, photo="https://x/p.jpg", photo_player="",
        thumbnail="https://x/t.jpg", share_link="https://x/s",
        link="https://x/l", hq_link="https://x/h", lq_link="https://x/q",
        hq_hls="", lq_hls="", credit_tags=[], name="A Song", artist="Someone",
        album="", date="", duration=180.0, plays=1, downloads=1, credits="",
        lyric="", artist_tags=[], hls_link="", related_songs=[], stories=[],
    )
    fields.update(overrides)
    return type("Song", (), fields)()


def test_song_by_id(client, monkeypatch):
    monkeypatch.setattr("app.routers.media.get_client", lambda: FakeClient())
    monkeypatch.setattr(serializers, "song", lambda item: {"id": item.id})

    r = client.get("/songs/1")

    assert r.status_code == 200
    assert r.json() == {"id": "1"}


def test_song_by_url(client, monkeypatch):
    seen = {}

    class Client:
        def get_song_by_id(self, song_id):
            seen["id"] = song_id
            return fake_song(id=song_id)

    monkeypatch.setattr("app.routers.media.get_client", lambda: Client())
    monkeypatch.setattr(serializers, "song", lambda item: {"id": item.id})

    r = client.get("/songs/by-url", params={"url": "https://play.radiojavan.com/song/my-song"})

    assert r.status_code == 200
    assert seen["id"] == "my-song"


def test_bad_url_is_a_bad_request(client):
    r = client.get("/songs/by-url", params={"url": "not a url"})

    assert r.status_code == 400
    assert r.json()["error"]["code"] == "bad_request"


def test_unknown_id_is_not_found(client, monkeypatch):
    monkeypatch.setattr("app.routers.media.get_client", lambda: FakeClient())

    r = client.get("/songs/missing")

    assert r.status_code == 404
    assert r.json()["error"]["code"] == "media_not_found"


class FakeClient:
    def get_song_by_id(self, song_id):
        if song_id == "missing":
            raise KeyError("plays")
        return fake_song(id=song_id)