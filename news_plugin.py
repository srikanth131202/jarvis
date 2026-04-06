"""
plugins/news_plugin.py — News Headlines Plugin
Fetches top headlines via NewsAPI (free tier) or RSS fallback.
Set NEWS_API_KEY env var, or it uses BBC RSS fallback automatically.
"""

import urllib.request
import urllib.parse
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from plugins.plugin_base import JarvisPlugin, PluginResult
from utils.logger import log

NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")
RSS_FEED     = "http://feeds.bbci.co.uk/news/rss.xml"


class NewsPlugin(JarvisPlugin):
    name        = "news"
    description = "Top news headlines (NewsAPI or BBC RSS)"
    triggers    = ["news", "headlines", "what's happening", "latest",
                   "current events", "top stories"]
    version     = "1.0.0"
    author      = "Jarvis System"

    def handle(self, user_input: str, params: dict) -> PluginResult:
        try:
            headlines = (
                self._from_newsapi(params.get("query", ""))
                if NEWS_API_KEY
                else self._from_rss()
            )
            if not headlines:
                return PluginResult(speech="No headlines available right now, Sir.",
                                    success=False)

            # Speech: read top 3
            speech_items = [f"{i+1}. {h['title']}" for i, h in enumerate(headlines[:3])]
            speech   = "Here are today's top headlines. " + ". ".join(speech_items)
            display  = "\n".join(
                f"📰 {h['title']}" + (f" — {h.get('source','')}" if h.get('source') else "")
                for h in headlines[:5]
            )
            return PluginResult(speech=speech, display=display,
                                data={"headlines": headlines[:5]})

        except Exception as e:
            log(f"NewsPlugin error: {e}")
            return PluginResult(speech="Couldn't fetch the news, Sir.", success=False)

    def _from_newsapi(self, query: str = "") -> list[dict]:
        base = "https://newsapi.org/v2/"
        if query:
            url = f"{base}everything?q={urllib.parse.quote(query)}&apiKey={NEWS_API_KEY}&pageSize=5"
        else:
            url = f"{base}top-headlines?country=us&apiKey={NEWS_API_KEY}&pageSize=5"

        with urllib.request.urlopen(url, timeout=5) as r:
            data = json.loads(r.read())
        return [
            {"title": a["title"], "source": a["source"]["name"], "url": a["url"]}
            for a in data.get("articles", [])
        ]

    def _from_rss(self) -> list[dict]:
        """BBC RSS fallback — no API key needed."""
        with urllib.request.urlopen(RSS_FEED, timeout=5) as r:
            content = r.read().decode("utf-8")

        import re
        titles = re.findall(r"<title><!\[CDATA\[(.*?)\]\]></title>", content)
        # Skip the channel title (first item)
        return [{"title": t, "source": "BBC News"} for t in titles[1:6]]
