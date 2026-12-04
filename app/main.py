from importlib.metadata import PackageNotFoundError, version

from fastapi import FastAPI

from app import __version__
from app.errors import install_handlers
from app.routers import browse, media, people, playlists, search

try:
    LIBRARY_VERSION: str = version("radiojavanapi")
except PackageNotFoundError:
    LIBRARY_VERSION = "not installed"


def create_app() -> FastAPI:
    app = FastAPI(
        title="radiojavanapi-rest",
        version=__version__,
        description=(
            "REST API layer for radiojavanapi.: public "
            "RadioJavan data, no authentication"
        ),
    )
    install_handlers(app)

    for module in (media, people, playlists, search, browse):
        app.include_router(module.router)

    @app.get("/health", tags=["meta"])
    async def health() -> dict:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/build", tags=["meta"])
    async def build() -> dict:
        """What version is actually running."""
        return {"rest_version": __version__, "library_version": LIBRARY_VERSION}

    return app


app = create_app()
