import requests
import json
import os

def fetch_news(api_key, query="flood OR tsunami", page_size=10):
    url = (
        "https://newsapi.org/v2/everything?"
        f"q={query}&"
        "language=en&"
        "sortBy=publishedAt&"
        f"pageSize={page_size}&"
        f"apiKey={api_key}"
    )
    response = requests.get(url)
    return response.json().get("articles", [])

def save_news(articles, file_path="data/raw/news.json"):
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(articles, f, indent=2, ensure_ascii=False)
