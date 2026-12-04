from typing import Any

from radiojavanapi.models import (
    Album,
    Artist,
    MusicPlaylist,
    Podcast,
    PodcastTrackSync,
    ShortData,
    ShortUser,
    Song,
    Story,
    User,
    Video,
    VideoPlaylist,
)


def _url(value: Any) -> str | None:
    return None if value in (None, "") else str(value)


def short_data(item: ShortData) -> dict:
    return {
        "id": item.id,
        "title": item.title,
        "name": item.name or None,
        "artist": item.artist or None,
        "permlink": item.permlink or None,
        "created_at": item.created_at,
        "photo": _url(item.photo),
        "photo_player": _url(item.photo_player),
        "share_link": _url(item.share_link),
    }


def short_user(item: ShortUser) -> dict:
    return {
        "display_name": item.display_name,
        "username": item.username,
        "thumbnail": _url(item.thumbnail),
        "share_link": _url(item.share_link),
    }


def _media_base(item) -> dict:
    """Fields every RJBaseModel subclass carries."""
    return {
        "id": item.id,
        "title": item.title,
        "permlink": item.permlink,
        "created_at": item.created_at,
        "likes": item.likes,
        "dislikes": item.dislikes,
        "photo": _url(item.photo),
        "photo_player": _url(item.photo_player),
        "thumbnail": _url(getattr(item, "thumbnail", None)),
        "share_link": _url(item.share_link),
        "link": _url(item.link),
        "hq_link": _url(item.hq_link),
        "lq_link": _url(item.lq_link),
        "hq_hls": _url(item.hq_hls),
        "lq_hls": _url(item.lq_hls),
        "credit_tags": list(item.credit_tags),
    }


def song(item: Song) -> dict:
    return {
        **_media_base(item),
        "name": item.name,
        "artist": item.artist,
        "album": item.album or None,
        "date": item.date or None,
        "duration": item.duration,
        "plays": item.plays,
        "downloads": item.downloads,
        "credits": item.credits or None,
        "lyric": item.lyric or None,
        "artist_tags": list(item.artist_tags),
        "hls_link": _url(item.hls_link),
        "related": [short_data(r) for r in item.related_songs],
        "stories": [story(s) for s in item.stories],
    }


def video(item: Video) -> dict:
    return {
        **_media_base(item),
        "name": item.name,
        "artist": item.artist,
        "date": item.date or None,
        "views": item.views,
        "artist_tags": list(item.artist_tags),
        "related": [short_data(r) for r in item.related_videos],
    }


def podcast_track(track: PodcastTrackSync) -> dict:
    return {"time": track.time, "text": track.text, "mp3": track.mp3}


def podcast(item: Podcast) -> dict:
    return {
        **_media_base(item),
        "date": item.date,
        "short_date": item.short_date,
        "is_talk": item.is_talk,
        "duration": item.duration,
        "hls_link": _url(item.hls_link),
        "plays": item.plays,
        "show_permlink": item.show_permlink or None,
        "tracklist": item.tracklist,
        "tracklist_synced": [podcast_track(t) for t in item.tracklist_synced],
        "related": [short_data(r) for r in item.related_podcasts],
    }


def album(item: Album) -> dict:
    return {
        "id": item.id,
        "name": item.name,
        "artist": item.artist,
        "created_at": item.created_at,
        "date": item.date,
        "share_link": _url(item.share_link),
        "tracks": [song(t) for t in item.tracks],
    }


def artist(item: Artist) -> dict:
    return {
        "name": item.name,
        "plays": item.plays,
        "photo": _url(item.photo),
        "photo_player": _url(item.photo_player),
        "photo_thumbnail": _url(item.photo_thumbnail),
        "background": _url(item.background),
        "share_link": _url(item.share_link),
        "following": item.following,
        "followers_count": item.followers_count,
        "latest_song": short_data(item.latest_song) if item.latest_song else None,
        "songs": [short_data(s) for s in item.songs],
        "albums": [short_data(a) for a in item.albums],
        "videos": [short_data(v) for v in item.videos],
        "podcasts": [short_data(p) for p in item.podcasts],
        "music_playlists": [short_data(p) for p in item.music_playlists],
    }


def story(item: Story) -> dict:
    return {
        "id": item.id,
        "hash_id": item.hash_id,
        "title": item.title,
        "location": item.location,
        "song": item.song,
        "song_id": item.song_id,
        "artist": item.artist,
        "link": _url(item.link),
        "hq_link": _url(item.hq_link),
        "lq_link": _url(item.lq_link),
        "photo": _url(item.photo),
        "thumbnail": _url(item.thumbnail),
        "share_link": _url(item.share_link),
        "is_verified": item.is_verified,
        "likes": item.likes,
        "likes_pretty": item.likes_pretty,
        "user": short_user(item.user),
        "is_my_story": item.is_my_story,
    }


def music_playlist(item: MusicPlaylist) -> dict:
    return {
        "id": item.id,
        "title": item.title,
        "count": item.count,
        "created_at": item.created_at,
        "created_by": item.created_by,
        "last_updated_at": item.last_updated_at,
        "share_link": _url(item.share_link),
        "followers": item.followers,
        "is_public": item.is_public,
        "has_custom_photo": item.has_custom_photo,
        "photo": _url(item.photo),
        "photo_player": _url(item.photo_player),
        "thumbnail": _url(item.thumbnail),
        "songs": [song(s) for s in item.songs],
    }


def video_playlist(item: VideoPlaylist) -> dict:
    return {
        "id": item.id,
        "title": item.title,
        "count": item.count,
        "created_at": item.created_at,
        "last_updated_at": item.last_updated_at,
        "share_link": _url(item.share_link),
        "photo": _url(item.photo),
        "photo_player": _url(item.photo_player),
        "thumbnail": _url(item.thumbnail),
        "videos": [video(v) for v in item.videos],
    }


def user(item: User) -> dict:
    return {
        "name": item.name,
        "firstname": item.firstname,
        "lastname": item.lastname,
        "display_name": item.display_name,
        "username": item.username,
        "bio": item.bio or None,
        "share_link": _url(item.share_link),
        "has_subscription": item.has_subscription,
        "has_custom_photo": item.has_custom_photo,
        "is_verified": item.is_verified,
        "photo": _url(item.photo),
        "thumbnail": _url(item.thumbnail),
        "followers_count": item.followers_count,
        "following_count": item.following_count,
        "following": item.following,
        "playlists_count": item.playlists_count,
        "songs_count": item.songs_count,
        "artists_count": item.artists_count,
        "artists_name": list(item.artists_name),
        "stories": [story(s) for s in item.stories],
        "music_playlists": [short_data(p) for p in item.music_playlists],
    }