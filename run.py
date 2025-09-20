import os
import json
from langdetect import detect
from src.youtube_api import search_videos, get_comments
from src.preprocess import clean_comment
from src.news_api import fetch_news, save_news

# Ensure folders exist
os.makedirs("data/raw", exist_ok=True)
os.makedirs("data/processed", exist_ok=True)

# Define hazard keywords
HAZARD_KEYWORDS = [
    "flood", "flash flood", "tsunami", "cyclone", 
    "hurricane", "typhoon", "storm surge", "ocean"
]

def contains_hazard(text: str) -> bool:
    return any(kw.lower() in text.lower() for kw in HAZARD_KEYWORDS)

def is_english(text: str) -> bool:
    try:
        return detect(text) == "en"
    except:
        return False

def fetch_and_clean_youtube():
    video_ids = search_videos("floods OR tsunami OR cyclone", max_results=100)
    all_comments = []
    for vid in video_ids:
        comments = get_comments(vid, max_results=100)
        for c in comments:
            cleaned = clean_comment(c["comment"])
            if cleaned and contains_hazard(cleaned) and is_english(cleaned):
                all_comments.append({
                    "video_id": vid,
                    "comment": cleaned,
                    "published_at": c["published_at"]
                })
    return all_comments

def fetch_and_clean_news(api_key):
    articles = fetch_news(api_key, query="flood OR tsunami OR hurricane", page_size=50)
    cleaned_articles = []
    for article in articles:
        text = f"{article['title']} {article['description']}"
        if contains_hazard(text) and is_english(text):
            cleaned_articles.append({
                "source": article["source"]["name"],
                "title": article["title"],
                "description": article["description"],
                "url": article["url"],
                "published_at": article["publishedAt"]
            })
    return cleaned_articles

def main():
    API_KEY = "8eac308aaa9e46fb800439dad106a137"

    # YouTube comments
    yt_comments = fetch_and_clean_youtube()
    with open("data/processed/cleaned_youtube_comments.json", "w", encoding="utf-8") as f:
        json.dump(yt_comments, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved {len(yt_comments)} hazard-related YouTube comments")

    # News articles
    news_articles = fetch_and_clean_news(API_KEY)
    save_news(news_articles)  # Assuming save_news writes to data/raw/news.json
    print(f"✅ Saved {len(news_articles)} hazard-related news articles")

if __name__ == "__main__":
    main()
