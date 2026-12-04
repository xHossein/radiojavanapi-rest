from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse

from app import serializers
from app.deps import get_client
from app.security import rate_limit, require_api_key

router = APIRouter(
    tags=["search"],
    dependencies=[Depends(require_api_key), Depends(rate_limit)],
)



@router.get("/search")
def search(q: str = Query(..., min_length=1)) -> JSONResponse:
    results = get_client().search(q)
    body = {
        "query": results.query,
        "songs": [serializers.short_data(x) for x in results.songs],
        "albums": [serializers.short_data(x) for x in results.albums],
        "videos": [serializers.short_data(x) for x in results.videos],
        "podcasts": [serializers.short_data(x) for x in results.podcasts],
        "music_playlists": [serializers.short_data(x) for x in results.music_playlists],
        "shows": [serializers.short_data(x) for x in results.shows],
        "users": [serializers.short_user(x) for x in results.users],
        "artist_names": list(results.artist_names),
    }
    return JSONResponse(body)


@router.get("/misc/trending-searches")
def trending_searches() -> JSONResponse:
    return JSONResponse({"items": get_client().get_trending_searches()})


@router.get("/misc/tv-stream")
def tv_stream() -> JSONResponse:
    return JSONResponse({"url": get_client().get_tv_stream()})