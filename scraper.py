"""
scraper.py  -  Fresh, date-filtered UPSC news.

Root causes of "same news every day" (all fixed here):
  1. No date filtering on RSS  -> articles from days ago passed freely
  2. No cross-day dedup        -> same titles kept appearing in every run
  3. Google News had no date window -> returned stale results
  4. InShorts HTML selectors broke silently

What this version does differently:
  - Every RSS item's pubDate is parsed; anything older than 36 hours is dropped
  - A seen_titles.json log tracks titles already published so they NEVER repeat
  - Google News queries now carry &when:1d for strict 24-hour window
  - Added Economic Times RSS and Business Standard RSS for better coverage
  - InShorts now uses their JSON API (much more reliable than HTML scraping)
  - Parallel fetching with ThreadPoolExecutor
  - All emoji removed from print() to avoid Windows cp1252 crash
"""

import requests
import json
import os
import re
import time
from bs4 import BeautifulSoup
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed

HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/124.0.0.0 Safari/537.36'
    ),
    'Accept-Language': 'en-US,en;q=0.9',
}

MAX_AGE_HOURS  = 36
SEEN_LOG_FILE  = "seen_titles.json"
MAX_SEEN_DAYS  = 7


# ── Helpers ──────────────────────────────────────────────────────

def _today():
    return datetime.now().strftime("%Y-%m-%d")


def _clean(text):
    if not text:
        return ""
    text = re.sub(r'<[^>]+>', ' ', str(text))
    text = re.sub(r'\s+', ' ', text).strip()
    text = text.encode('ascii', 'ignore').decode('ascii')
    return text


def _fetch(url, timeout=14):
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
        r.raise_for_status()
        return r
    except Exception as e:
        print(f"    [fetch error] {url[:70]} -> {e}")
        return None


def _norm_title(title):
    return re.sub(r'\W+', '', title.lower())[:80]


# ── Cross-day seen-titles log ────────────────────────────────────

def _load_seen():
    if not os.path.exists(SEEN_LOG_FILE):
        return {}
    try:
        with open(SEEN_LOG_FILE, 'r') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_seen(seen):
    try:
        with open(SEEN_LOG_FILE, 'w') as f:
            json.dump(seen, f, indent=2)
    except Exception:
        pass


def _purge_old_seen(seen):
    cutoff = (datetime.now() - timedelta(days=MAX_SEEN_DAYS)).strftime("%Y-%m-%d")
    return {k: v for k, v in seen.items() if v >= cutoff}


# ── pubDate parser ───────────────────────────────────────────────

def _parse_pubdate(item, ns):
    for tag in ('pubDate', 'published', 'updated', 'dc:date'):
        el = item.find(tag)
        if el is None:
            el = item.find(f'atom:{tag}', ns)
        if el is not None and el.text:
            raw = el.text.strip()
            try:
                return parsedate_to_datetime(raw)
            except Exception:
                pass
            for fmt in ('%Y-%m-%dT%H:%M:%S%z', '%Y-%m-%dT%H:%M:%SZ',
                        '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
                try:
                    dt = datetime.strptime(raw[:19], fmt[:19])
                    return dt.replace(tzinfo=timezone.utc)
                except Exception:
                    pass
    return None


def _is_recent(pub_dt, max_age_hours=MAX_AGE_HOURS):
    if pub_dt is None:
        return True
    now = datetime.now(timezone.utc)
    if pub_dt.tzinfo is None:
        pub_dt = pub_dt.replace(tzinfo=timezone.utc)
    return (now - pub_dt) <= timedelta(hours=max_age_hours)


# ── Generic RSS parser ───────────────────────────────────────────

def _parse_rss(url, source_name, max_items=10, strict_date=True):
    articles = []
    resp = _fetch(url)
    if not resp:
        return articles
    try:
        root = ET.fromstring(resp.content)
        ns   = {'atom': 'http://www.w3.org/2005/Atom',
                'dc':   'http://purl.org/dc/elements/1.1/'}
        items = root.findall('.//item') or root.findall('.//atom:entry', ns)

        for item in items[:max_items * 3]:
            if len(articles) >= max_items:
                break

            pub_dt = _parse_pubdate(item, ns)
            if strict_date and not _is_recent(pub_dt):
                continue

            title_el = item.find('title') or item.find('atom:title', ns)
            title = _clean(title_el.text if title_el is not None else '')
            if not title or len(title) < 20:
                continue

            desc_el = (item.find('description') or item.find('summary')
                       or item.find('atom:summary', ns) or item.find('content'))
            desc = _clean(desc_el.text if desc_el is not None else '')
            if not desc or len(desc) < len(title):
                desc = title

            link_el = item.find('link') or item.find('atom:link', ns)
            url_val = '#'
            if link_el is not None:
                url_val = (link_el.text or link_el.get('href', '#') or '#').strip()

            art_date = pub_dt.strftime("%Y-%m-%d") if pub_dt else _today()

            articles.append({
                'title':   title[:200],
                'content': desc[:900],
                'source':  source_name,
                'date':    art_date,
                'url':     url_val,
            })

    except Exception as e:
        print(f"    [RSS parse error] {source_name}: {e}")

    return articles


# ── Individual source fetchers ───────────────────────────────────

def get_pib_articles():
    print("  Fetching PIB...")
    feeds = [
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3",
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=1",
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=2",
        "https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=4",
    ]
    all_arts = []
    for feed in feeds:
        arts = _parse_rss(feed, 'PIB', max_items=6, strict_date=True)
        all_arts.extend(arts)
    print(f"    PIB: {len(all_arts)}")
    return all_arts


def get_dd_news_articles():
    print("  Fetching DD News...")
    arts = _parse_rss("https://ddnews.gov.in/feed/", 'DD News',
                      max_items=6, strict_date=True)
    print(f"    DD News: {len(arts)}")
    return arts


def get_hindu_articles():
    print("  Fetching The Hindu...")
    feeds = [
        "https://www.thehindu.com/news/national/?service=rss",
        "https://www.thehindu.com/feeder/default.rss",
        "https://feeds.feedburner.com/TheHinduNational",
        "https://www.thehindu.com/news/national/feed/",
    ]
    for feed in feeds:
        arts = _parse_rss(feed, 'The Hindu', max_items=8, strict_date=True)
        if arts:
            print(f"    The Hindu: {len(arts)}")
            return arts
    print("    The Hindu: 0")
    return []


def get_indian_express_articles():
    print("  Fetching Indian Express...")
    arts = _parse_rss(
        "https://indianexpress.com/section/india/feed/",
        'Indian Express', max_items=8, strict_date=True)
    print(f"    Indian Express: {len(arts)}")
    return arts


def get_hindustan_times_articles():
    print("  Fetching Hindustan Times...")
    feeds = [
        "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml",
        "https://www.hindustantimes.com/rss/homepage",
    ]
    for feed in feeds:
        arts = _parse_rss(feed, 'Hindustan Times', max_items=6, strict_date=True)
        if arts:
            print(f"    Hindustan Times: {len(arts)}")
            return arts
    print("    Hindustan Times: 0")
    return []


def get_economic_times_articles():
    print("  Fetching Economic Times...")
    feeds = [
        "https://economictimes.indiatimes.com/news/politics-and-nation/rssfeeds/1052732854.cms",
        "https://economictimes.indiatimes.com/rssfeeds/1977021501.cms",
        "https://economictimes.indiatimes.com/news/economy/rssfeeds/1373380680.cms",
    ]
    all_arts = []
    for feed in feeds:
        arts = _parse_rss(feed, 'Economic Times', max_items=5, strict_date=True)
        all_arts.extend(arts)
    print(f"    Economic Times: {len(all_arts)}")
    return all_arts


def get_business_standard_articles():
    print("  Fetching Business Standard...")
    feeds = [
        "https://www.business-standard.com/rss/politics-and-economy-10601.rss",
        "https://www.business-standard.com/rss/home_page_top_stories.rss",
    ]
    for feed in feeds:
        arts = _parse_rss(feed, 'Business Standard', max_items=6, strict_date=True)
        if arts:
            print(f"    Business Standard: {len(arts)}")
            return arts
    print("    Business Standard: 0")
    return []


def get_google_news_rss():
    """Google News RSS with when:1d to restrict to last 24 hours."""
    print("  Fetching Google News...")
    queries = [
        "India+government+policy",
        "Supreme+Court+India",
        "RBI+India+economy",
        "India+parliament+bill",
        "India+environment+climate",
        "ISRO+India+space",
        "India+foreign+policy",
        "India+defense+security",
        "India+scheme+yojana",
        "India+election",
    ]
    articles = []

    def fetch_one(q):
        url = (f"https://news.google.com/rss/search"
               f"?q={q}+when:1d&hl=en-IN&gl=IN&ceid=IN:en")
        return _parse_rss(url, 'Google News', max_items=3, strict_date=True)

    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(fetch_one, q): q for q in queries}
        for fut in as_completed(futs):
            try:
                articles.extend(fut.result())
            except Exception as e:
                print(f"    Google News error: {e}")

    print(f"    Google News: {len(articles)}")
    return articles


def get_inshorts_articles():
    """InShorts via JSON API - much more reliable than HTML scraping."""
    print("  Fetching InShorts...")
    articles = []
    categories = ['national', 'politics', 'science', 'business', 'world']
    for cat in categories:
        try:
            url  = f"https://inshorts.com/api/en/news?category={cat}&max_limit=5&include_card_data=true"
            resp = _fetch(url, timeout=8)
            if not resp:
                continue
            data  = resp.json()
            items = (data.get('data', {}).get('news_list')
                     or data.get('news_list') or [])
            for item in items[:4]:
                news    = item.get('news_obj', item)
                title   = _clean(news.get('title', '') or news.get('headline', ''))
                content = _clean(news.get('content', '') or news.get('description', ''))
                if not title or len(title) < 20:
                    continue
                epoch = news.get('created_at') or news.get('published_at')
                if epoch:
                    pub_dt = datetime.fromtimestamp(int(epoch) / 1000, tz=timezone.utc)
                    if not _is_recent(pub_dt):
                        continue
                    art_date = pub_dt.strftime("%Y-%m-%d")
                else:
                    art_date = _today()
                articles.append({
                    'title':   title[:200],
                    'content': (content or title)[:900],
                    'source':  'InShorts',
                    'date':    art_date,
                    'url':     '#',
                })
        except Exception as e:
            print(f"    InShorts {cat} error: {e}")
        time.sleep(0.1)
    print(f"    InShorts: {len(articles)}")
    return articles


# ── Main Scraper class ────────────────────────────────────────────

class Scraper:
    def __init__(self):
        self.driver = None

    def scrape_all(self):
        today = _today()
        print(f"\nScraping UPSC content for {today} ...")

        fetchers = [
            get_pib_articles,
            get_google_news_rss,
            get_hindu_articles,
            get_indian_express_articles,
            get_hindustan_times_articles,
            get_dd_news_articles,
            get_inshorts_articles,
            get_economic_times_articles,
            get_business_standard_articles,
        ]

        all_articles = []
        with ThreadPoolExecutor(max_workers=6) as ex:
            futs = {ex.submit(fn): fn.__name__ for fn in fetchers}
            for fut in as_completed(futs):
                try:
                    all_articles.extend(fut.result())
                except Exception as e:
                    print(f"    Fetcher error ({futs[fut]}): {e}")

        # ── Cross-day dedup ───────────────────────────────────────
        seen_log = _load_seen()
        seen_log = _purge_old_seen(seen_log)

        seen_this_run = set()
        unique        = []
        skipped_seen  = 0

        for art in all_articles:
            key = _norm_title(art['title'])
            if not key:
                continue
            if key in seen_this_run:
                continue
            if key in seen_log:
                skipped_seen += 1
                continue
            seen_this_run.add(key)
            if not art.get('date'):
                art['date'] = today
            unique.append(art)

        # Mark kept articles as seen
        for art in unique:
            seen_log[_norm_title(art['title'])] = today
        _save_seen(seen_log)

        today_count = sum(1 for a in unique if a['date'] == today)
        print(f"\nTotal unique articles : {len(unique)}")
        print(f"  From today  ({today}): {today_count}")
        print(f"  Older (<=36h)        : {len(unique) - today_count}")
        print(f"  Skipped (seen before): {skipped_seen}")

        return unique