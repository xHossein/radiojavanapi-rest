from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from radiojavanapi.helper import url_to_id

from app import serializers
from app.api_errors import bad_request
from app.deps import get_client
from app.security import rate_limit, require_api_key

router = APIRouter(
    tags=["media"],
    dependencies=[Depends(require_api_key), Depends(rate_limit)],
)


def _id_from_url(url: str) -> str:
    try:
        return url_to_id(url)
    except IndexError:
        raise bad_request("URL is not a RadioJavan media URL")


@router.get("/songs/by-url")
def get_song_by_url(url: str = Query(...)) -> JSONResponse:
    return JSONResponse(serializers.song(get_client().get_song_by_id(_id_from_url(url))))


@router.get("/songs/{song_id}")
def get_song(song_id: str) -> JSONResponse:
    return JSONResponse(serializers.song(get_client().get_song_by_id(song_id)))


@router.get("/videos/by-url")
def get_video_by_url(url: str = Query(...)) -> JSONResponse:
    return JSONResponse(serializers.video(get_client().get_video_by_id(_id_from_url(url))))


@router.get("/videos/{video_id}")
def get_video(video_id: str) -> JSONResponse:
    return JSONResponse(serializers.video(get_client().get_video_by_id(video_id)))


@router.get("/podcasts/by-url")
def get_podcast_by_url(url: str = Query(...)) -> JSONResponse:
    return JSONResponse(serializers.podcast(get_client().get_podcast_by_id(_id_from_url(url))))


@router.get("/podcasts/{podcast_id}")
def get_podcast(podcast_id: str) -> JSONResponse:
    return JSONResponse(serializers.podcast(get_client().get_podcast_by_id(podcast_id)))


@router.get("/albums/by-url")
def get_album_by_url(url: str = Query(...)) -> JSONResponse:
    return JSONResponse(serializers.album(get_client().get_album_by_id(_id_from_url(url))))


@router.get("/albums/{album_id}")
def get_album(album_id: str) -> JSONResponse:
    return JSONResponse(serializers.album(get_client().get_album_by_id(album_id)))
