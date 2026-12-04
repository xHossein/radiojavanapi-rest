import threading

from radiojavanapi import Client

from app.settings import get_settings

_local = threading.local()


def get_client() -> Client:
    """Return the Client belonging to the current worker thread."""
    client = getattr(_local, "client", None)
    if client is None:
        settings = get_settings()
        client = Client(timeout=settings.request_timeout)
        if settings.proxy_url:
            proxy = {"http": settings.proxy_url, "https": settings.proxy_url}
            client.set_proxy(proxy)
        _local.client = client
    return client


def reset_client() -> None:
    """Drop the current thread's client (used by tests)."""
    _local.client = None
