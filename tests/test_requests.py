def test_request_without_key_is_rejected(client, use_settings):
    use_settings(api_key="secret")

    r = client.get("/browse")

    assert r.status_code == 401
    assert r.json()["error"]["code"] == "unauthorized"


def test_request_with_key_gets_through(client, use_settings):
    use_settings(api_key="secret")

    assert client.get("/browse", headers={"X-API-Key": "secret"}).status_code == 200


def test_wrong_key_is_rejected(client, use_settings):
    use_settings(api_key="secret")

    assert client.get("/browse", headers={"X-API-Key": "nope"}).status_code == 401


def test_rate_limit_kicks_in(client, use_settings):
    use_settings(rate_limit_per_minute=2)

    codes = [client.get("/browse").status_code for _ in range(3)]

    assert codes == [200, 200, 429]


def test_rate_limited_response_carries_retry_after(client, use_settings):
    use_settings(rate_limit_per_minute=1)
    client.get("/browse")

    r = client.get("/browse")

    assert r.status_code == 429
    assert "Retry-After" in r.headers


def test_zero_disables_the_limit(client, use_settings):
    use_settings(rate_limit_per_minute=0)

    assert [client.get("/browse").status_code for _ in range(5)] == [200] * 5