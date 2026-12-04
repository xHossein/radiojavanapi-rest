<div align="center">

# radiojavanapi-rest

**RadioJavan public data over plain HTTP, from any language.**

A REST API layer for [radiojavanapi](https://github.com/xHossein/radiojavanapi),
for building bots, downloaders and frontends.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
[![publish-ghcr](https://github.com/xHossein/radiojavanapi-rest/actions/workflows/publish-ghcr.yml/badge.svg)](https://github.com/xHossein/radiojavanapi-rest/actions/workflows/publish-ghcr.yml)

[Quick start](#quick-start) · [Usage](#usage) · [Endpoints](#endpoints) · [Configuration](#configuration) · [Errors](#errors) · [Security](#security)

</div>

---

## Features

- **Media:** songs, videos, podcasts and albums, by ID or URL
- **People:** artists, users, followers, following and stories
- **Discovery:** search, playlists, trending and browse listings
- **Optional API key** and per-IP rate limiting
- **Run it your way:** Docker, Compose or plain Python

> [!NOTE]
> **v0.1 is read-only.** It serves public RadioJavan data, needs no RadioJavan
> login and performs no writes.

---

## Quick start

### Docker

No clone and no Python needed:

```bash
docker run --rm -p 8000:8000 xhossein/radiojavanapi-rest:latest
```

Then try it:

```bash
curl http://localhost:8000/health
```

The API is at **http://localhost:8000**, with interactive docs at
**http://localhost:8000/docs**. Press `Ctrl+C` to stop.

> [!WARNING]
> In Docker, rate limiting is **off** by default and no API key is set. If other
> machines can reach the port, read [Security](#security) first. For local-only
> use, bind to loopback: `-p 127.0.0.1:8000:8000`.

Pass settings with one `-e` each:

```bash
docker run --rm -p 8000:8000 \
  -e RJ_REST_API_KEY=YOUR_KEY \
  -e RJ_REST_RATE_LIMIT_PER_MINUTE=30 \
  -e RJ_REST_REQUEST_TIMEOUT=15 \
  xhossein/radiojavanapi-rest:latest
```

Images are published to Docker Hub as `xhossein/radiojavanapi-rest` and to GHCR
as `ghcr.io/xhossein/radiojavanapi-rest`.

### Docker Compose (build from source)

```bash
git clone https://github.com/xHossein/radiojavanapi-rest
cd radiojavanapi-rest
docker compose up --build
```

Stop it with `docker compose down`.

### Python (3.10+)

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -e .
python -m app
```

For development with auto-reload:

```bash
uvicorn app.main:app --reload --port 8000
```

---

## Usage

```bash
# Health
curl http://localhost:8000/health

# A song by RadioJavan URL
curl "http://localhost:8000/songs/by-url?url=https://play.radiojavan.com/song/sijal-baz-mirim-baham-(ft-sami-low)"

# Search
curl "http://localhost:8000/search?q=shadmehr"

# Second page of popular songs
curl "http://localhost:8000/browse/popular-songs?page=2"

# When an API key is configured
curl -H "X-API-Key: YOUR_KEY" http://localhost:8000/misc/trending-searches
```

Browse responses return 20 items per page. Keep paginating until `has_more` is
`false`:

```json
{"kind": "popular-songs", "page": 1, "has_more": true, "items": [...]}
```

---

## Endpoints

Full request and response details are in the interactive docs at `/docs`.

### Meta

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Liveness probe; never touches RadioJavan |
| GET | `/build` | REST version and installed library version |

### Media

| Method | Path | Description |
| --- | --- | --- |
| GET | `/songs/{id}` | Song by ID |
| GET | `/songs/by-url?url=` | Song by RadioJavan URL |
| GET | `/videos/{id}` | Video by ID |
| GET | `/videos/by-url?url=` | Video by URL |
| GET | `/podcasts/{id}` | Podcast by ID |
| GET | `/podcasts/by-url?url=` | Podcast by URL |
| GET | `/albums/{id}` | Album by ID |
| GET | `/albums/by-url?url=` | Album by URL |

### People

| Method | Path | Description |
| --- | --- | --- |
| GET | `/artists?name=` | Artist by exact name (query, not path) |
| GET | `/artists/by-url?url=` | Artist by URL |
| GET | `/users/{username}` | User by username |
| GET | `/users/{username}/followers` | Followers, as `{"items": [...]}` |
| GET | `/users/{username}/following` | Following, as `{"items": [...]}` |
| GET | `/stories/{hash_id}` | Story by hash ID |
| GET | `/stories/by-url?url=` | Story by URL |

### Playlists

| Method | Path | Description |
| --- | --- | --- |
| GET | `/playlists/music/{id}` | Music playlist |
| GET | `/playlists/video/{id}` | Video playlist |

### Search and browse

| Method | Path | Description |
| --- | --- | --- |
| GET | `/search?q=` | Search; short hits per media type |
| GET | `/browse` | List supported browse kinds |
| GET | `/browse/{kind}?page=` | One page of a listing |
| GET | `/misc/trending-searches` | Trending search terms |
| GET | `/misc/tv-stream` | RadioJavan TV HLS URL |

Supported values for `{kind}`:

| Type | Kinds |
| --- | --- |
| Songs | `trending-songs`, `popular-songs`, `featured-songs` |
| Albums | `latest-albums` |
| Videos | `trending-videos`, `popular-videos`, `featured-videos`, `latest-videos` |
| Podcasts | `popular-podcasts`, `featured-podcasts`, `talk-podcasts`, `shows-podcasts` |

---

## Configuration

Every setting is optional. Precedence:
**shell environment > `.env` > defaults**.

| Variable | Default | Description |
| --- | --- | --- |
| `RJ_REST_API_KEY` | unset | When set, data routes require `X-API-Key` |
| `RJ_REST_RATE_LIMIT_PER_MINUTE` | `60` local, `0` in Docker | Per-IP limit; `0` disables |
| `RJ_REST_REQUEST_TIMEOUT` | `30` | Upstream request timeout, in seconds |
| `RJ_REST_PROXY_URL` | unset | Proxy for upstream traffic, e.g. `socks5://127.0.0.1:8087` |
| `RJ_REST_HOST` | `127.0.0.1` | Bind address; the image sets `0.0.0.0` |
| `RJ_REST_PORT` | `8000` | Bind port |

How to set them:

- **`docker run`:** one `-e` per setting.
- **Compose:** edit the `environment:` block in `compose.yaml`, then run
  `docker compose up -d --force-recreate`.
- **Python:** run `cp .env.example .env` and edit `.env` file. 

### Changing the port

| You are using | Do this |
| --- | --- |
| `docker run` | `-p 9000:8000` |
| Compose | `HOST_PORT=9000 docker compose up` (PowerShell: `$env:HOST_PORT="9000"; docker compose up`) |
| `python -m app` | Set `RJ_REST_PORT=9000` in `.env` or the shell |
| uvicorn | `--port 9000` |

---

## Errors

Every error uses the same envelope, including those FastAPI raises itself:

```json
{"error": {"code": "media_not_found", "message": "media not found", "status": 404}}
```

| Status | Code | When |
| --- | --- | --- |
| 400 | `bad_request` | Malformed URL |
| 401 | `unauthorized` | `X-API-Key` missing or wrong |
| 404 | `media_not_found` | Unknown ID or URL |
| 404 | `not_found` | Unknown path or browse kind |
| 422 | `invalid_request` | Bad query parameter |
| 429 | `rate_limited` | Per-IP limit hit; `Retry-After` is set |
| 500 | `internal_error` | Bug in this service |
| 502 | `upstream_unreachable` | RadioJavan is unreachable |
| 502 | `upstream_schema_drift` | RadioJavan changed its payload |
| 504 | `upstream_timeout` | RadioJavan did not answer in time |

---

## Security

**Self-host this.** A public instance puts one shared egress IP in front of
RadioJavan for everyone, and one abusive client can get it banned.

If your instance is reachable by others:

- Set `RJ_REST_API_KEY`. Without it, the service is an open proxy to RadioJavan.
- Set `RJ_REST_RATE_LIMIT_PER_MINUTE` above `0`.

For local-only Docker use, bind to loopback with `-p 127.0.0.1:8000:8000`.

> [!IMPORTANT]
> This project is unofficial. Its upstream headers identify the service as the
> official desktop app because that is what the API expects. The API is
> reverse-engineered and may change without notice.

---

## License

[MIT](LICENSE)