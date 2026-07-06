import requests
import json
import time
import os
import random
import logging
from tqdm import tqdm
from config import (
    SUBREDDITS, MAX_POSTS_PER_FIGURE, MAX_COMMENTS_PER_POST,
    MAX_SUBREDDITS_TO_SEARCH, MIN_SCORE, MIN_COMMENT_LENGTH,
    MAX_TEXT_LENGTH, OUTPUT_DIR, RAW_DATA_FILE
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

CACHE_DIR = os.path.join(OUTPUT_DIR, "cache")
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# ─── Source 1: PullPush.io ─────────────────────────────────────────────────
# Historical Reddit archive, no auth, but can rate-limit under load
PULLPUSH_BASE  = "https://api.pullpush.io/reddit/search"
PULLPUSH_DELAY = 1.5

# ─── Source 2: Arctic Shift ────────────────────────────────────────────────
# Another Pushshift successor; requires subreddit filter but very reliable
ARCTIC_BASE  = "https://arctic-shift.photon-reddit.com/api"
ARCTIC_DELAY = 1.0

# ─── Source 3: Reddit public JSON ─────────────────────────────────────────
# No auth, recent posts only, strict rate limits — last resort / gap fill
REDDIT_BASE    = "https://www.reddit.com"
REDDIT_DELAY   = 5.0
REDDIT_HEADERS = {"User-Agent": "HistOracle/2.0 (historical figure sentiment research; academic)"}


class FigureNotFoundError(Exception):
    pass


def _jitter(base: float) -> float:
    """Add ±20 % random jitter to a sleep duration to avoid thundering herd."""
    return base * (0.8 + random.random() * 0.4)


def safe_get(url, params=None, headers=None, max_retries=5, base_delay=6):
    """
    GET with full exponential back-off + jitter.
    Returns parsed JSON on success, None on permanent failure.
    """
    for attempt in range(max_retries):
        try:
            resp = requests.get(
                url, headers=headers or {}, params=params, timeout=25
            )
            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code == 429:
                wait = _jitter(base_delay * (2 ** attempt))
                logger.warning(f"Rate limited [{url}]. Waiting {wait:.1f}s…")
                time.sleep(wait)
            elif resp.status_code in (403, 404, 410, 451, 522, 524):
                logger.debug(f"HTTP {resp.status_code} for {url} — permanent skip")
                return None
            elif resp.status_code in (500, 502, 503, 504):
                wait = _jitter(base_delay * (attempt + 1))
                logger.debug(f"HTTP {resp.status_code} for {url} — transient, retry in {wait:.1f}s")
                time.sleep(wait)
            else:
                logger.debug(f"HTTP {resp.status_code} for {url}")
                time.sleep(_jitter(base_delay))
        except requests.Timeout:
            logger.debug(f"Timeout (attempt {attempt+1}) for {url}")
            time.sleep(_jitter(base_delay * (attempt + 1)))
        except requests.ConnectionError:
            logger.debug(f"Connection error (attempt {attempt+1}) for {url}")
            time.sleep(_jitter(base_delay * (attempt + 1)))
        except Exception as e:
            logger.debug(f"Request error (attempt {attempt+1}): {e}")
            time.sleep(_jitter(base_delay))
    logger.warning(f"All {max_retries} attempts failed for {url}")
    return None


# ─────────────────────────────────────────────────────────────────────────────
# SOURCE 1 — PullPush.io  (bulk historical, global text search)
# ─────────────────────────────────────────────────────────────────────────────

def _pullpush_posts(figure_name, subreddit=None, limit=100):
    params = {
        "q": figure_name,
        "size": limit,
        "sort": "desc",
        "sort_type": "score",
    }
    if subreddit:
        params["subreddit"] = subreddit
    data = safe_get(f"{PULLPUSH_BASE}/submission/", params=params)
    time.sleep(_jitter(PULLPUSH_DELAY))
    if not data:
        return []

    posts = []
    for item in data.get("data", []):
        score = item.get("score", 0)
        if score < MIN_SCORE:
            continue
        posts.append({
            "id":           item.get("id", ""),
            "title":        item.get("title", "")[:MAX_TEXT_LENGTH],
            "body":         item.get("selftext", "")[:MAX_TEXT_LENGTH],
            "score":        score,
            "url":          item.get("url", ""),
            "subreddit":    item.get("subreddit", subreddit or "unknown"),
            "num_comments": item.get("num_comments", 0),
            "source":       "pullpush",
        })
    return posts


def _pullpush_comments(figure_name, subreddit=None, limit=100):
    params = {
        "q": figure_name,
        "size": limit,
        "sort": "desc",
        "sort_type": "score",
    }
    if subreddit:
        params["subreddit"] = subreddit
    data = safe_get(f"{PULLPUSH_BASE}/comment/", params=params)
    time.sleep(_jitter(PULLPUSH_DELAY))
    if not data:
        return []

    comments = []
    for item in data.get("data", []):
        body = item.get("body", "").strip()
        if len(body) < MIN_COMMENT_LENGTH or body in ("[deleted]", "[removed]"):
            continue
        comments.append({
            "text":    body[:MAX_TEXT_LENGTH],
            "score":   item.get("score", 0),
            "post_id": item.get("link_id", "").replace("t3_", ""),
            "source":  "pullpush",
        })
    return comments


def scrape_pullpush(figure_name):
    all_posts, all_comments, seen_ids = [], [], set()

    # Targeted per-subreddit search
    for sub in SUBREDDITS[:MAX_SUBREDDITS_TO_SEARCH]:
        for p in _pullpush_posts(figure_name, subreddit=sub, limit=100):
            if p["id"] not in seen_ids:
                seen_ids.add(p["id"])
                all_posts.append(p)
        all_comments.extend(_pullpush_comments(figure_name, subreddit=sub, limit=100))

    # Global (no subreddit filter) — broader coverage
    for p in _pullpush_posts(figure_name, subreddit=None, limit=100):
        if p["id"] not in seen_ids:
            seen_ids.add(p["id"])
            all_posts.append(p)
    all_comments.extend(_pullpush_comments(figure_name, subreddit=None, limit=100))

    logger.info(f"  PullPush → {len(all_posts)} posts, {len(all_comments)} comments")
    return all_posts, all_comments, seen_ids


# ─────────────────────────────────────────────────────────────────────────────
# SOURCE 2 — Arctic Shift  (per-subreddit title search, very stable)
# ─────────────────────────────────────────────────────────────────────────────

def _arctic_posts(figure_name, subreddit, limit=100):
    """
    Arctic Shift requires a subreddit anchor; title filter narrows to the figure.
    Returns at most `limit` posts scored above MIN_SCORE.
    """
    params = {
        "subreddit": subreddit,
        "title":     figure_name,
        "limit":     limit,
    }
    data = safe_get(f"{ARCTIC_BASE}/posts/search", params=params)
    time.sleep(_jitter(ARCTIC_DELAY))
    if not data:
        return []

    posts = []
    for item in data.get("data", []):
        score = item.get("score", 0)
        if score < MIN_SCORE:
            continue
        posts.append({
            "id":           item.get("id", ""),
            "title":        item.get("title", "")[:MAX_TEXT_LENGTH],
            "body":         item.get("selftext", "")[:MAX_TEXT_LENGTH],
            "score":        score,
            "url":          item.get("url", ""),
            "subreddit":    item.get("subreddit", subreddit),
            "num_comments": item.get("num_comments", 0),
            "source":       "arctic_shift",
        })
    return posts


def scrape_arctic_shift(figure_name, seen_ids):
    new_posts = []
    for sub in SUBREDDITS[:MAX_SUBREDDITS_TO_SEARCH]:
        for p in _arctic_posts(figure_name, subreddit=sub, limit=100):
            if p["id"] not in seen_ids:
                seen_ids.add(p["id"])
                new_posts.append(p)
    logger.info(f"  Arctic Shift → {len(new_posts)} additional posts")
    return new_posts


# ─────────────────────────────────────────────────────────────────────────────
# SOURCE 3 — Reddit public JSON  (recent posts, low rate limit, gap fill only)
# ─────────────────────────────────────────────────────────────────────────────

def _reddit_json_posts(figure_name, subreddit=None, limit=25):
    if subreddit:
        url    = f"{REDDIT_BASE}/r/{subreddit}/search.json"
        params = {"q": figure_name, "sort": "top", "t": "year",
                  "limit": limit, "restrict_sr": "on"}
    else:
        url    = f"{REDDIT_BASE}/search.json"
        params = {"q": figure_name, "sort": "top", "t": "year", "limit": limit}

    data = safe_get(url, params=params, headers=REDDIT_HEADERS, base_delay=12)
    time.sleep(_jitter(REDDIT_DELAY))
    if not data:
        return []

    posts = []
    for child in data.get("data", {}).get("children", []):
        if child.get("kind") != "t3":
            continue
        post = child["data"]
        if post.get("score", 0) < MIN_SCORE:
            continue
        posts.append({
            "id":           post.get("id", ""),
            "title":        post.get("title", "")[:MAX_TEXT_LENGTH],
            "body":         post.get("selftext", "")[:MAX_TEXT_LENGTH],
            "score":        post.get("score", 0),
            "url":          post.get("url", ""),
            "subreddit":    post.get("subreddit", ""),
            "num_comments": post.get("num_comments", 0),
            "source":       "reddit_json",
        })
    return posts


def scrape_reddit_json(figure_name, seen_ids):
    new_posts = []
    # Only hit 2 subreddits + global to respect the strict public rate limit
    for sub in SUBREDDITS[:2]:
        for p in _reddit_json_posts(figure_name, subreddit=sub, limit=25):
            if p["id"] not in seen_ids:
                seen_ids.add(p["id"])
                new_posts.append(p)

    for p in _reddit_json_posts(figure_name, subreddit=None, limit=25):
        if p["id"] not in seen_ids:
            seen_ids.add(p["id"])
            new_posts.append(p)

    logger.info(f"  Reddit JSON → {len(new_posts)} additional recent posts")
    return new_posts


# ─────────────────────────────────────────────────────────────────────────────
# Cache helpers
# ─────────────────────────────────────────────────────────────────────────────

def _cache_path(figure_name):
    safe = figure_name.lower().replace(" ", "_").replace("/", "_")
    return os.path.join(CACHE_DIR, f"{safe}.json")


def load_cache(figure_name):
    path = _cache_path(figure_name)
    if os.path.exists(path):
        with open(path) as f:
            data = json.load(f)
        logger.info(f"  Cache hit for '{figure_name}' — "
                    f"{len(data.get('posts',[]))} posts, "
                    f"{len(data.get('comments',[]))} comments")
        return data
    return None


def save_cache(figure_name, figure_data):
    path = _cache_path(figure_name)
    with open(path, "w") as f:
        json.dump(figure_data, f, indent=2)


# ─────────────────────────────────────────────────────────────────────────────
# Main orchestrator
# ─────────────────────────────────────────────────────────────────────────────

def scrape_figure(figure_name, use_cache=True):
    """
    Scrape a historical figure from three sources with automatic fallback.
    Result is cached per figure so re-runs skip already-fetched data.
    """
    if use_cache:
        cached = load_cache(figure_name)
        if cached:
            return cached

    logger.info(f"Scraping '{figure_name}'…")

    # ── Source 1: PullPush (bulk, historical, global) ──────────────────────
    posts, comments, seen_ids = scrape_pullpush(figure_name)

    # ── Source 2: Arctic Shift (per-subreddit title search) ────────────────
    arctic_posts = scrape_arctic_shift(figure_name, seen_ids)
    posts.extend(arctic_posts)

    # ── Source 3: Reddit JSON (recent posts, gap fill) ─────────────────────
    # Only bother if combined coverage is thin
    if len(posts) < 20:
        logger.info("  Low coverage — engaging Reddit JSON for recent posts…")
        recent_posts = scrape_reddit_json(figure_name, seen_ids)
        posts.extend(recent_posts)

    total_posts    = len(posts)
    total_comments = len(comments)

    if not posts and not comments:
        raise FigureNotFoundError(f"No data found for '{figure_name}'")

    logger.info(f"'{figure_name}' total: {total_posts} posts, {total_comments} comments")

    figure_data = {
        "figure":   figure_name,
        "posts":    posts,
        "comments": comments,
    }
    save_cache(figure_name, figure_data)
    return figure_data


def run_scraper(figures_list=None):
    """Main entry point — scrapes all figures and writes raw_reddit_data.json."""
    from config import HISTORICAL_FIGURES
    if figures_list is None:
        figures_list = HISTORICAL_FIGURES

    dataset = []
    failed  = []

    for figure in tqdm(figures_list, desc="Scraping figures"):
        try:
            figure_data = scrape_figure(figure)
            dataset.append(figure_data)
        except FigureNotFoundError as e:
            logger.warning(str(e))
            failed.append(figure)
        except Exception as e:
            logger.error(f"Failed '{figure}': {e}")
            failed.append(figure)
        time.sleep(_jitter(2.0))

    output_path = os.path.join(OUTPUT_DIR, RAW_DATA_FILE)
    with open(output_path, "w") as f:
        json.dump({"dataset": dataset, "failed": failed}, f, indent=2)
    logger.info(f"Saved raw data → {output_path}")
    if failed:
        logger.warning(f"Failed figures: {failed}")

    return dataset


if __name__ == "__main__":
    run_scraper()
