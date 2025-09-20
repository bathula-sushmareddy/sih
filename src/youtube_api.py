from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config.settings import API_KEY

# Build YouTube client
youtube = build("youtube", "v3", developerKey=API_KEY)

def search_videos(query, max_results=50):
    """Search YouTube videos by keyword with pagination support."""
    video_ids = []
    next_page_token = None
    fetched = 0
    per_request = min(max_results, 50)  # YouTube max 50 per request

    while fetched < max_results:
        try:
            request = youtube.search().list(
                q=query,
                part="id",
                type="video",
                maxResults=per_request,
                pageToken=next_page_token
            )
            response = request.execute()
            for item in response["items"]:
                video_ids.append(item["id"]["videoId"])
                fetched += 1
                if fetched >= max_results:
                    break
            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break
        except HttpError as e:
            print(f"⚠️ Error fetching videos: {e}")
            break

    return video_ids


def get_comments(video_id, max_results=100):
    """Fetch comments for a video with pagination and disabled-comment handling."""
    comments = []
    per_request = min(max_results, 100)  # YouTube max 100 per request

    try:
        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=per_request,
            textFormat="plainText"
        )

        while request:
            response = request.execute()
            for item in response["items"]:
                snippet = item["snippet"]["topLevelComment"]["snippet"]
                comments.append({
                    "video_id": video_id,
                    "comment": snippet["textDisplay"],
                    "published_at": snippet["publishedAt"]
                })
            request = youtube.commentThreads().list_next(request, response)
            if len(comments) >= max_results:
                break

    except HttpError as e:
        if e.resp.status == 403:
            print(f"⚠️ Comments disabled for video {video_id}, skipping...")
        else:
            raise e

    return comments
