import feedparser
import httpx
import asyncio
from typing import List, Dict
from bs4 import BeautifulSoup

async def fetch_feed(client: httpx.AsyncClient, url: str) -> List[Dict]:
    try:
        response = await client.get(url, timeout=10.0)
        response.raise_for_status()
        feed = feedparser.parse(response.content)
        
        items = []
        for entry in feed.entries[:5]: # Limit to top 5 per feed
            raw_summary = entry.get("summary", "") or entry.get("description", "")
            soup = BeautifulSoup(raw_summary, "html.parser")
            summary = soup.get_text()

            items.append({
                "title": entry.get("title", "No Title"),
                "link": entry.get("link", "#"),
                "summary": summary,
                "source": feed.feed.get("title", url),
                "published": entry.get("published", "")
            })
        return items
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return []

async def fetch_rss_feeds(urls: List[str]) -> List[Dict]:
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; FuturisticTrendsBot/1.0)"
    }
    async with httpx.AsyncClient(headers=headers, follow_redirects=True) as client:
        tasks = [fetch_feed(client, url) for url in urls]
        results = await asyncio.gather(*tasks)
        
    # Flatten the list of lists
    return [item for sublist in results for item in sublist]
