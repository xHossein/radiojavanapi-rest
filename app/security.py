import time
from collections import defaultdict

from fastapi import Header, HTTPException, Request

from app.settings import get_settings

# Simple fixed-window counters: {ip: (window_start, count)}
_buckets: dict[str, tuple[float, int]] = defaultdict(lambda: (0.0, 0))


async def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    expected = get_settings().api_key
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="invalid or missing X-API-Key")


async def rate_limit(request: Request) -> None:
    limit = get_settings().rate_limit_per_minute
    if limit <= 0:
        return

    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    window_start, count = _buckets[ip]

    if now - window_start >= 60:
        _buckets[ip] = (now, 1)
        return

    if count >= limit:
        raise HTTPException(
            status_code=429,
            detail="rate limit exceeded",
            headers={"Retry-After": str(int(60 - (now - window_start)) or 1)},
        )

    _buckets[ip] = (window_start, count + 1)


def reset_rate_limits() -> None:
    _buckets.clear()