import pytest
from unittest.mock import MagicMock
from app.services.fetcher import fetch_feed
import httpx

@pytest.mark.asyncio
async def test_fetch_feed_strips_html():
    # Mock response content with HTML entities and tags
    # feedparser handles decoding entities usually, but let's see.
    # If the feed has <description><![CDATA[<p>Summary</p>]]></description>, feedparser returns the HTML.

    rss_content = """<?xml version="1.0" encoding="UTF-8" ?>
    <rss version="2.0">
    <channel>
        <title>Test Feed</title>
        <item>
            <title>Test Article</title>
            <description><![CDATA[<p>This is a <b>summary</b> with <a href="#">links</a>.</p>]]></description>
            <link>http://example.com/article</link>
        </item>
    </channel>
    </rss>
    """

    # Mock httpx client
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.content = rss_content.encode('utf-8')
    mock_response.raise_for_status.return_value = None

    # We need to make client.get an async mock or return a future
    async def async_get(*args, **kwargs):
        return mock_response

    mock_client.get = async_get

    items = await fetch_feed(mock_client, "http://example.com/rss")

    assert len(items) == 1
    print(f"Summary: {items[0]['summary']}")
    # The current implementation (before fix) will return the HTML
    # We want it to be "This is a summary with links."
    # So this assertion will fail initially
    assert items[0]["summary"].strip() == "This is a summary with links."


from unittest.mock import patch
from app.services.fetcher import fetch_rss_feeds

@pytest.mark.asyncio
async def test_fetch_rss_feeds_sets_user_agent():
    with patch('httpx.AsyncClient') as MockClient:
        # Mock the client instance
        mock_instance = MockClient.return_value
        mock_instance.__aenter__.return_value = mock_instance

        # We need to mock fetch_feed as well to avoid actual network calls or further errors
        with patch('app.services.fetcher.fetch_feed', return_value=[]) as mock_fetch_feed:
            await fetch_rss_feeds(["http://example.com/rss"])

            # Check if AsyncClient was called with headers
            args, kwargs = MockClient.call_args
            assert "headers" in kwargs
            assert "User-Agent" in kwargs["headers"]
            assert "FuturisticTrendsBot" in kwargs["headers"]["User-Agent"]
