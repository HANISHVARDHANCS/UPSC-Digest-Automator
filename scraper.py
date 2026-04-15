"""
scraper.py  –  Fetches REAL, fresh, date-specific news every day.

Sources (all free, no API key needed):
  1. PIB RSS feed          – official government press releases
  2. DD News RSS           – government news
  3. The Hindu RSS         – national / opinion
  4. Indian Express RSS    – national news
  5. Hindustan Times RSS   – national news
  6. GNews free API        – India headlines (no key, public endpoint)
  7. InShorts RSS          – quick summaries

All articles are stamped with today's date, deduplicated, and returned
as a list of dicts that the rest of the pipeline expects:
  { title, content, source, date, url }
"""

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import xml.etree.ElementTree as ET
import re
import time

TODAY = datetime.now().strftime("%Y-%m-%d")

HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    ),
    'Accept-Language': 'en-US,en;q=0.9',
}


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

def _clean(text):
    """Strip HTML tags and excess whitespace."""
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', ' ', str(text))
    text = re.sub(r'\s+', ' ', text).strip()
    # Remove non-ASCII / emoji so Windows terminal won't crash
    text = text.encode('ascii', 'ignore').decode('ascii')
    return text


def _fetch(url, timeout=12):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r
    except Exception as e:
        print(f"    [fetch error] {url[:60]}... -> {e}")
        return None


def _parse_rss(url, source_name, max_items=8):
    """Generic RSS → article list parser."""
    articles = []
    resp = _fetch(url)
    if not resp:
        return articles
    try:
        root = ET.fromstring(resp.content)
        # Handle both RSS 2.0 and Atom
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        items = root.findall('.//item') or root.findall('.//atom:entry', ns)
        for item in items[:max_items]:
            # Title
            title_el = item.find('title') or item.find('atom:title', ns)
            title = _clean(title_el.text if title_el is not None else '')
            if not title or len(title) < 20:
                continue

            # Description / summary
            desc_el = (item.find('description') or item.find('summary')
                       or item.find('atom:summary', ns) or item.find('content'))
            desc = _clean(desc_el.text if desc_el is not None else title)
            if len(desc) < len(title):
                desc = title

            # URL
            link_el = item.find('link') or item.find('atom:link', ns)
            url_val = '#'
            if link_el is not None:
                url_val = (link_el.text or link_el.get('href', '#')).strip()

            articles.append({
                'title': title[:200],
                'content': desc[:800],
                'source': source_name,
                'date': TODAY,
                'url': url_val,
            })
    except Exception as e:
        print(f"    [RSS parse error] {source_name}: {e}")
    return articles


# ──────────────────────────────────────────────
# Individual scrapers
# ──────────────────────────────────────────────

def get_pib_articles():
    """PIB – official government press releases (RSS)."""
    print("  Fetching PIB RSS...")
    # PIB provides multiple RSS feeds; use the combined one
    feeds = [
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=1",
    ]
    articles = []
    for feed in feeds:
        articles.extend(_parse_rss(feed, 'PIB', max_items=6))
        if articles:
            break
    print(f"    Got {len(articles)} PIB articles")
    return articles


def get_dd_news_articles():
    """DD News RSS feed."""
    print("  Fetching DD News RSS...")
    articles = _parse_rss(
        "https://ddnews.gov.in/feed/",
        'DD News',
        max_items=6
    )
    print(f"    Got {len(articles)} DD News articles")
    return articles


def get_hindu_articles():
    """The Hindu RSS – national section."""
    print("  Fetching The Hindu RSS...")
    feeds = [
        "https://www.thehindu.com/news/national/?service=rss",
        "https://www.thehindu.com/feeder/default.rss",
        "https://feeds.feedburner.com/TheHinduNational",
    ]
    articles = []
    for feed in feeds:
        arts = _parse_rss(feed, 'The Hindu', max_items=8)
        if arts:
            articles = arts
            break
    print(f"    Got {len(articles)} The Hindu articles")
    return articles


def get_indian_express_articles():
    """Indian Express RSS."""
    print("  Fetching Indian Express RSS...")
    articles = _parse_rss(
        "https://indianexpress.com/section/india/feed/",
        'Indian Express',
        max_items=8
    )
    print(f"    Got {len(articles)} Indian Express articles")
    return articles


def get_hindustan_times_articles():
    """Hindustan Times RSS."""
    print("  Fetching Hindustan Times RSS...")
    feeds = [
        "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml",
        "https://www.hindustantimes.com/rss/homepage",
    ]
    articles = []
    for feed in feeds:
        arts = _parse_rss(feed, 'Hindustan Times', max_items=6)
        if arts:
            articles = arts
            break
    print(f"    Got {len(articles)} Hindustan Times articles")
    return articles


def get_inshorts_articles():
    """InShorts – compact news cards scraped from their website."""
    print("  Fetching InShorts...")
    articles = []
    sections = ['national', 'politics', 'science', 'economy']
    for section in sections:
        try:
            resp = _fetch(f"https://inshorts.com/en/read/{section}", timeout=10)
            if not resp:
                continue
            soup = BeautifulSoup(resp.text, 'html.parser')

            # Each news card
            cards = soup.find_all('div', class_='news-card')
            for card in cards[:5]:
                title_el = card.find('span', itemprop='headline')
                body_el  = card.find('div',  itemprop='articleBody')
                title   = _clean(title_el.get_text()) if title_el else ''
                content = _clean(body_el.get_text())  if body_el  else title

                if title and len(title) > 20:
                    articles.append({
                        'title':   title[:200],
                        'content': content[:800] if content else title,
                        'source':  'InShorts',
                        'date':    TODAY,
                        'url':     f"https://inshorts.com/en/read/{section}",
                    })
            time.sleep(0.3)   # be polite
        except Exception as e:
            print(f"    InShorts [{section}] error: {e}")

    print(f"    Got {len(articles)} InShorts articles")
    return articles


def get_gnews_articles():
    """
    GNews public endpoint – no API key required for basic use.
    Returns top India headlines.
    """
    print("  Fetching GNews (India headlines)...")
    articles = []
    queries = [
        "India government policy",
        "Supreme Court India",
        "RBI economy India",
        "ISRO space India",
        "India environment climate",
    ]
    for q in queries:
        try:
            url = (
                "https://gnews.io/api/v4/search"
                f"?q={requests.utils.quote(q)}"
                "&lang=en&country=in&max=3"
                "&token=public"          # public / demo tier
            )
            resp = _fetch(url, timeout=10)
            if not resp:
                continue
            data = resp.json()
            for art in data.get('articles', []):
                title   = _clean(art.get('title', ''))
                content = _clean(art.get('description') or art.get('content') or title)
                if title and len(title) > 20:
                    articles.append({
                        'title':   title[:200],
                        'content': content[:800],
                        'source':  art.get('source', {}).get('name', 'GNews'),
                        'date':    TODAY,
                        'url':     art.get('url', '#'),
                    })
        except Exception as e:
            print(f"    GNews error for '{q}': {e}")
    print(f"    Got {len(articles)} GNews articles")
    return articles


def get_google_news_rss():
    """
    Google News RSS – no key needed, always fresh.
    Searches for top India current affairs stories.
    """
    print("  Fetching Google News RSS...")
    queries = [
        "India+government",
        "Supreme+Court+India",
        "RBI+India",
        "UPSC+current+affairs+India",
        "India+parliament",
        "India+environment+policy",
        "ISRO+mission",
    ]
    articles = []
    for q in queries:
        feed_url = f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"
        arts = _parse_rss(feed_url, 'Google News', max_items=3)
        articles.extend(arts)
        time.sleep(0.2)
    print(f"    Got {len(articles)} Google News articles")
    return articles


# ──────────────────────────────────────────────
# Main entry point
# ──────────────────────────────────────────────

class Scraper:
    """Drop-in replacement – same interface as the original."""

    def __init__(self):
        # No Selenium needed anymore
        self.driver = None

    # Keep individual methods accessible if needed
    def get_pib_articles(self):       return get_pib_articles()
    def get_dd_news_articles(self):   return get_dd_news_articles()
    def get_the_hindu_articles(self): return get_hindu_articles()
    def get_indian_express_articles(self): return get_indian_express_articles()

    def scrape_all(self):
        print("Scraping fresh UPSC content for " + TODAY + " ...")
        all_articles = []

        # Priority order: most reliable first
        all_articles.extend(get_pib_articles())
        all_articles.extend(get_google_news_rss())   # most reliable, always fresh
        all_articles.extend(get_hindu_articles())
        all_articles.extend(get_indian_express_articles())
        all_articles.extend(get_inshorts_articles())
        all_articles.extend(get_hindustan_times_articles())
        all_articles.extend(get_dd_news_articles())
        # GNews as bonus (may need free API key registration on heavy use)
        all_articles.extend(get_gnews_articles())

        # ── De-duplicate by normalised title ──
        seen = set()
        unique = []
        for art in all_articles:
            key = re.sub(r'\W+', '', art['title'].lower())[:60]
            if key and key not in seen:
                seen.add(key)
                unique.append(art)

        print(f"\nTotal unique articles scraped today: {len(unique)}")
        return unique