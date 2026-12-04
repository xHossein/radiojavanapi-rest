from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from radiojavanapi.helper import url_to_id

from app import serializers
from app.api_errors import bad_request
from app.deps import get_client
from app.security import rate_limit, require_api_key

router = APIRouter(
    tags=["people"],
    dependencies=[Depends(require_api_key), Depends(rate_limit)],
)


@router.get("/artists")
def get_artist(name: str = Query(..., description="Exact artist name on RadioJavan")) -> JSONResponse:
    client = get_client()
    return JSONResponse(serializers.artist(client.get_artist_by_name(name)))


@router.get("/artists/by-url")
def get_artist_by_url(url: str = Query(...)) -> JSONResponse:
    client = get_client()
    return JSONResponse(serializers.artist(client.get_artist_by_url(url)))


@router.get("/users/{username}")
def get_user(username: str) -> JSONResponse:
    client = get_client()
    return JSONResponse(serializers.user(client.get_user_by_username(username)))


@router.get("/users/{username}/followers")
def get_user_followers(username: str) -> JSONResponse:
    client = get_client()
    items = [serializers.short_user(u) for u in client.get_user_followers(username)]
    return JSONResponse({"items": items})


@router.get("/users/{username}/following")
def get_user_following(username: str) -> JSONResponse:
    client = get_client()
    items = [serializers.short_user(u) for u in client.get_user_following(username)]
    return JSONResponse({"items": items})


@router.get("/stories/{hash_id}")
def get_story(hash_id: str) -> JSONResponse:
    client = get_client()
    return JSONResponse(serializers.story(client.get_story_by_hash_id(hash_id)))


@router.get("/stories")
def get_story_by_url(url: str = Query(...)) -> JSONResponse:
    client = get_client()
    try:
        ident = url_to_id(url)
    except IndexError:
        raise bad_request("URL is not a RadioJavan story URL")
    return JSONResponse(serializers.story(client.get_story_by_hash_id(ident)))