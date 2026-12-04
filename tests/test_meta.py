def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_build_reports_versions(client):
    body = client.get("/build").json()
    assert body["rest_version"]
    assert body["library_version"]


def test_health_stays_open_when_api_key_is_set(client, use_settings):
    use_settings(api_key="secret")

    assert client.get("/health").status_code == 200
    assert client.get("/songs/1").status_code == 401