from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from app.services.fetcher import fetch_rss_feeds
from app.services.ai import analyze_trends
from app.config import RSS_FEEDS
import uvicorn

app = FastAPI()

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

@app.get("/")
async def root(request: Request):
    try:
        articles = await fetch_rss_feeds(RSS_FEEDS)
        analysis = await analyze_trends(articles)
    except Exception as e:
        print(f"Error: {e}")
        articles = []
        analysis = f"<p>Error loading data: {e}</p>"
        
    return templates.TemplateResponse("index.html", {
        "request": request,
        "articles": articles[:10],
        "analysis": analysis
    })

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)