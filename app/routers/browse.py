from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from app import serializers
from app.api_errors import not_found
from app.deps import get_client
from app.security import rate_limit, require_api_key

router = APIRouter(
    tags=["browse"],
    dependencies=[Depends(require_api_key), Depends(rate_limit)],
)

# kind -> (endpoint, type)
BROWSE_KINDS: dict[str, tuple[str, str]] = {
    "trending-songs": ("mp3s", "trending"),
    "popular-songs": ("mp3s", "popular"),
    "featured-songs": ("mp3s", "featured"),
    "latest-albums": ("mp3s", "albums"),
    "trending-videos": ("videos", "trending"),
    "popular-videos": ("videos", "popular"),
    "featured-videos": ("videos", "featured"),
    "latest-videos": ("videos", "latest"),
    "popular-podcasts": ("podcasts", "popular"),
    "featured-podcasts": ("podcasts", "featured"),
    "talk-podcasts": ("podcasts", "talk"),
    "shows-podcasts": ("podcasts", "shows"),
}

_LISTING_SERIALIZERS = {
    "trending-songs": serializers.song,
    "popular-songs": serializers.song,
    "featured-songs": serializers.song,
    "latest-albums": serializers.album,
    "trending-videos": serializers.video,
    "popular-videos": serializers.video,
    "featured-videos": serializers.video,
    "latest-videos": serializers.video,
    "popular-podcasts": serializers.podcast,
    "featured-podcasts": serializers.podcast,
    "talk-podcasts": serializers.podcast,
    "shows-podcasts": serializers.podcast,
}


@router.get("/browse/{kind}")
def browse(
    kind: str,
    page: int = Query(1, ge=1, description="1-based page number, 20 items per page"),
) -> JSONResponse:
    if kind not in BROWSE_KINDS:
        raise not_found("browse kind", kind)

    endpoint, listing_type = BROWSE_KINDS[kind]
    result = get_client().browse_page(endpoint, listing_type, page)

    items = [(_LISTING_SERIALIZERS[kind])(item) for item in result["items"]]
    body = {
        "kind": kind,
        "page": result["page"],
        "has_more": result["has_more"],
        "items": items,
    }
    return JSONResponse(body)


@router.get("/browse")
def list_kinds() -> JSONResponse:
    """Discover the supported browse kinds."""
    return JSONResponse({"items": sorted(BROWSE_KINDS)})