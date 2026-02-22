import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

RSS_FEEDS = [
    "https://www.reddit.com/r/Futurology/.rss",
    "https://www.reddit.com/r/technology/.rss",
    "https://www.reddit.com/r/finance/.rss",
    "https://www.reddit.com/r/Singularity/.rss",
    "https://feeds.feedburner.com/TechCrunch/"
]