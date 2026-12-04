from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from app import serializers
from app.deps import get_client
from app.security import rate_limit, require_api_key

router = APIRouter(
    prefix="/playlists",
    tags=["playlists"],
    dependencies=[Depends(require_api_key), Depends(rate_limit)],
)



@router.get("/music/{playlist_id}")
def get_music_playlist(playlist_id: str) -> JSONResponse:
    client = get_client()
    return JSONResponse(serializers.music_playlist(client.get_music_playlist_by_id(playlist_id)))


@router.get("/video/{playlist_id}")
def get_video_playlist(playlist_id: str) -> JSONResponse:
    client = get_client()
    return JSONResponse(serializers.video_playlist(client.get_video_playlist_by_id(playlist_id)))