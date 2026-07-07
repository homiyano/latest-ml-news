"""Fetchers for ML/AI news from RSS feeds, Reddit, Hacker News, and arXiv.

Each fetcher returns a list of dicts with the shape:
    {"id": str, "title": str, "link": str, "source": str, "text": str}

"id" is a stable unique key used for dedup. "text" is the raw body/description
used as input to the summarizer (may be empty).
"""
import requests
import feedparser

# Reddit blocks the default UA (and often anonymous requests from datacenter
# IPs) with a 403, so a realistic browser UA gives the best chance of success.
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

RSS_FEEDS = {
    "OpenAI": "https://openai.com/news/rss.xml",
    "Google DeepMind": "https://deepmind.google/blog/rss.xml",
    "MIT Tech Review AI": "https://www.technologyreview.com/topic/artificial-intelligence/feed",
    "BAIR (Berkeley)": "https://bair.berkeley.edu/blog/feed.xml",
    "Hugging Face": "https://huggingface.co/blog/feed.xml",
}

REDDIT_SUBREDDITS = ["MachineLearning", "artificial", "LocalLLaMA"]

HN_QUERY = "AI OR \"machine learning\" OR LLM OR \"deep learning\""

ARXIV_QUERY = "cat:cs.LG OR cat:cs.CL OR cat:cs.AI"


def fetch_rss(limit_per_feed=5):
    items = []
    headers = {"User-Agent": USER_AGENT}
    for source, url in RSS_FEEDS.items():
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            feed = feedparser.parse(resp.content)
            for entry in feed.entries[:limit_per_feed]:
                items.append({
                    "id": entry.get("link", entry.get("id", "")),
                    "title": entry.get("title", "").strip(),
                    "link": entry.get("link", ""),
                    "source": source,
                    "text": entry.get("summary", entry.get("description", "")),
                })
        except Exception as e:
            print(f"[rss] failed to fetch {source}: {e}")
    return items


def fetch_reddit(limit_per_sub=5):
    items = []
    headers = {"User-Agent": USER_AGENT}
    for sub in REDDIT_SUBREDDITS:
        url = f"https://www.reddit.com/r/{sub}/top.json?limit={limit_per_sub}&t=day"
        try:
            resp = requests.get(url, headers=headers, timeout=15)
            resp.raise_for_status()
            for child in resp.json()["data"]["children"]:
                post = child["data"]
                link = f"https://reddit.com{post['permalink']}"
                items.append({
                    "id": link,
                    "title": post.get("title", "").strip(),
                    "link": link,
                    "source": f"r/{sub}",
                    "text": post.get("selftext", ""),
                })
        except Exception as e:
            print(f"[reddit] failed to fetch r/{sub}: {e}")
    return items


def fetch_hackernews(limit=8):
    items = []
    url = "https://hn.algolia.com/api/v1/search_by_date"
    params = {"tags": "story", "query": HN_QUERY, "hitsPerPage": limit}
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        for hit in resp.json().get("hits", []):
            link = hit.get("url") or f"https://news.ycombinator.com/item?id={hit['objectID']}"
            items.append({
                "id": link,
                "title": hit.get("title", "").strip(),
                "link": link,
                "source": "Hacker News",
                "text": "",
            })
    except Exception as e:
        print(f"[hackernews] failed to fetch: {e}")
    return items


def fetch_arxiv(limit=8):
    items = []
    url = "http://export.arxiv.org/api/query"
    params = {
        "search_query": ARXIV_QUERY,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "max_results": limit,
    }
    try:
        resp = requests.get(url, params=params, timeout=20)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        for entry in feed.entries:
            items.append({
                "id": entry.get("id", ""),
                "title": " ".join(entry.get("title", "").split()),
                "link": entry.get("id", ""),
                "source": "arXiv",
                "text": entry.get("summary", ""),
            })
    except Exception as e:
        print(f"[arxiv] failed to fetch: {e}")
    return items


def fetch_all(items_per_source=5):
    return (
        fetch_rss(items_per_source)
        + fetch_reddit(items_per_source)
        + fetch_hackernews(items_per_source)
        + fetch_arxiv(items_per_source)
    )
