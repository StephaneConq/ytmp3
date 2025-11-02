from typing import Tuple, Optional
import os
import httpx

def _pick_best_thumbnail_from_api(thumbnails: Optional[dict]) -> Optional[str]:
    """
    Pick the best thumbnail URL from YouTube Data API's thumbnails object.
    Expects a mapping like { quality: { url, width, height }, ... }.
    Returns the URL of the largest thumbnail by area.
    """
    if not thumbnails or not isinstance(thumbnails, dict):
        return None

    candidates = []
    for _, t in thumbnails.items():
        if not isinstance(t, dict):
            continue
        url = t.get("url")
        w = t.get("width") or 0
        h = t.get("height") or 0
        if url:
            candidates.append((w * h, w, h, url))

    if not candidates:
        return None

    candidates.sort()
    return candidates[-1][3]


def get_video_name_and_thumbnail(video_id: str, api_key: Optional[str] = None) -> Tuple[str, Optional[str]]:
    """
    Given a YouTube video ID, return (title, thumbnail_url) using the YouTube Data API v3.

    Looks for the API key in the function argument first, then the YOUTUBE_API_KEY environment variable.

    Raises:
        ValueError: if inputs are invalid or metadata could not be retrieved.
    """
    if not video_id or not isinstance(video_id, str):
        raise ValueError("video_id must be a non-empty string")

    key = api_key or os.getenv("YOUTUBE_API_KEY")
    if not key:
        raise ValueError("YouTube API key missing. Pass api_key or set YOUTUBE_API_KEY env var.")

    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {
        "part": "snippet",
        "id": video_id,
        "key": key,
    }

    try:
        with httpx.Client(timeout=10) as client:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
    except httpx.HTTPStatusError as e:
        # Include API error details if present
        detail = None
        try:
            detail = e.response.json()
        except Exception:
            detail = e.response.text if e.response is not None else None
        raise ValueError(f"YouTube API error: {e}. Details: {detail}") from e
    except Exception as e:
        raise ValueError(f"Unexpected error while calling YouTube API: {e}") from e

    items = (data or {}).get("items", [])
    if not items:
        raise ValueError("Video not found or no metadata returned by YouTube API")

    snippet = items[0].get("snippet", {})
    title = snippet.get("title")
    if not title:
        raise ValueError("Could not determine video title from YouTube API response")

    thumbnails = snippet.get("thumbnails")
    thumbnail_url = _pick_best_thumbnail_from_api(thumbnails)
    return title, thumbnail_url