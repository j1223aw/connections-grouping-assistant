"""
check_traffic.py

Real-Time & Persistent Historical Traffic Engine for connectionsassistant.com.
Queries Google Cloud Logging for Firebase Hosting CDN requests, filters strictly
for genuine human HTML page visits, displays live (last 60m) + today's activity,
and persists daily visitor totals permanently to traffic_history.json.

Usage:
  python check_traffic.py             # Today's live traffic + recent saved history
  python check_traffic.py --days 30   # Backfill up to 30 days into traffic_history.json
  python check_traffic.py --history   # Print full saved daily history table
"""

import argparse
import json
import re
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

GCLOUD_BIN = r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"
PROJECT_ID = "connections-assistant-74f96"
HISTORY_FILE = Path(__file__).resolve().parent / "traffic_history.json"
EST_TZ = timezone(timedelta(hours=-5))

VALID_PAGE_RE = re.compile(
    r"^(/|/index\.html|/scratchboard\.html|/breakdowns\.html|"
    r"/breakdowns/[\w\-]+\.html|/strategy\.html|/faq\.html|"
    r"/nyt-connections-guide\.html|/about\.html|/contact\.html|"
    r"/privacy\.html|/terms\.html)$"
)

BOT_PATTERNS = [
    r"googlebot", r"bingbot", r"yandex", r"baidu", r"ahrefs",
    r"semrush", r"mj12", r"dotbot", r"petalbot", r"bytespider",
    r"crawler", r"spider", r"bot\b", r"headless", r"python-urllib",
    r"curl", r"wget", r"go-http-client", r"censys", r"netcraft",
    r"phantomjs", r"postman", r"uptime", r"facebookexternalhit",
    r"twitterbot", r"applebot", r"gptbot", r"claudebot", r"perplexity",
    r"adsbot", r"mediapartners", r"lighthouse",
    r"connectionsassistant-telemetryprobe",
]
BOT_REGEX = re.compile("|".join(BOT_PATTERNS), re.IGNORECASE)

PROBE_EXTENSIONS = (
    ".env", ".git", ".php", ".aspx", ".jsp", ".action",
    "wp-admin", "wp-content", "wp-includes", "xmlrpc",
    ".sql", ".tar", ".gz",
)

STATIC_EXTENSIONS = (
    ".css", ".js", ".png", ".jpg", ".jpeg", ".ico",
    ".json", ".xml", ".txt", ".svg", ".webp",
)


def parse_args() -> argparse.Namespace:
    """Parse CLI options for live vs historical traffic inspection."""
    parser = argparse.ArgumentParser(
        description="Analyze live and persistent historical visitors on connectionsassistant.com"
    )
    parser.add_argument(
        "--today",
        action="store_true",
        default=True,
        help="Analyze today since midnight EST (default behavior when --days is 0)",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=0,
        help="Query past N days from Cloud Logging (up to 30) and merge into traffic_history.json",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=15000,
        help="Maximum log entries to fetch from Cloud Logging (default: 15000)",
    )
    parser.add_argument(
        "--history",
        action="store_true",
        help="Display all days stored in traffic_history.json instead of only the last 14 days",
    )
    return parser.parse_args()


def normalize_path(url: str) -> str:
    """Strip scheme, domain, and query parameters from a request URL."""
    clean_url = url.split("?")[0]
    path = re.sub(
        r"^https?://(www\.)?(connectionsassistant\.com|connections-assistant-74f96\.web\.app)",
        "",
        clean_url,
    )
    return path or "/"


def fetch_logs(since_iso: str, limit: int, status_200_only: bool) -> list[dict]:
    """Fetch projected Firebase Hosting CDN logs via gcloud CLI."""
    log_filter = f'resource.type="firebase_domain" AND timestamp >= "{since_iso}"'
    if status_200_only:
        log_filter += " AND (httpRequest.status=200 OR httpRequest.status=304)"

    projection = (
        "json(timestamp,httpRequest.remoteIp,httpRequest.userAgent,"
        "httpRequest.requestUrl,httpRequest.referer,httpRequest.status,"
        "jsonPayload.remoteIpCity,jsonPayload.remoteIpCountry)"
    )
    cmd = [
        GCLOUD_BIN, "logging", "read",
        log_filter,
        f"--project={PROJECT_ID}",
        f"--format={projection}",
        f"--limit={limit}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Cloud Logging query failed: {res.stderr.strip()}")
    if not res.stdout.strip():
        return []
    return json.loads(res.stdout)


def load_history() -> dict:
    """Load persisted daily visitor history from disk."""
    if not HISTORY_FILE.exists():
        return {"days": {}, "updated_at": ""}
    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("days"), dict):
            return data
    except Exception:
        pass
    return {"days": {}, "updated_at": ""}


def merge_and_save_history(
    by_day_ips: dict[str, set[str]],
    by_day_views: Counter,
    by_day_pages: dict[str, Counter],
    now_est: datetime,
) -> dict:
    """Merge freshly queried daily counts into traffic_history.json without shrinking prior totals."""
    history = load_history()
    days_map: dict[str, dict] = history.setdefault("days", {})

    for day_key, ips in by_day_ips.items():
        fresh_unique = len(ips)
        fresh_views = by_day_views[day_key]
        existing = days_map.get(day_key, {})

        best_unique = max(fresh_unique, int(existing.get("unique_visitors", 0)))
        best_views = max(fresh_views, int(existing.get("pageviews", 0)))

        if fresh_views >= int(existing.get("pageviews", 0)):
            top_pages = dict(by_day_pages[day_key].most_common(10))
        else:
            top_pages = existing.get("top_pages", {})

        days_map[day_key] = {
            "unique_visitors": best_unique,
            "pageviews": best_views,
            "top_pages": top_pages,
        }

    history["updated_at"] = now_est.strftime("%Y-%m-%d %I:%M:%S %p EST")
    ordered_days = {k: days_map[k] for k in sorted(days_map.keys())}
    history["days"] = ordered_days
    HISTORY_FILE.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
    return history


def classify_entries(entries: list[dict], now_utc: datetime) -> dict:
    """Classify projected Cloud Logging entries into human visits, bots, static assets, and probes."""
    human_visits = []
    live_60m = []
    googlebot_requests = []
    other_crawlers = []
    vulnerability_scanners = []
    static_assets = []

    by_day_ips: dict[str, set[str]] = defaultdict(set)
    by_day_views: Counter = Counter()
    by_day_pages: dict[str, Counter] = defaultdict(Counter)
    referrers: Counter = Counter()

    for entry in entries:
        http_req = entry.get("httpRequest", {})
        payload = entry.get("jsonPayload", {})

        ip = http_req.get("remoteIp", "")
        ua = http_req.get("userAgent", "")
        url = http_req.get("requestUrl", "")
        status = int(http_req.get("status", 0))
        ts_str = entry.get("timestamp", "")
        city_raw = payload.get("remoteIpCity", "")
        country_raw = payload.get("remoteIpCountry", "")

        path = normalize_path(url)
        city = city_raw.title() if city_raw else "Unknown"
        country = country_raw.upper() if country_raw else "??"

        record = {
            "ip": ip,
            "ua": ua,
            "path": path,
            "status": status,
            "ts_str": ts_str,
            "city": city,
            "country": country,
        }

        if any(probe in path.lower() for probe in PROBE_EXTENSIONS):
            vulnerability_scanners.append(record)
            continue

        if "googlebot" in ua.lower():
            googlebot_requests.append(record)
            continue
        if BOT_REGEX.search(ua):
            other_crawlers.append(record)
            continue

        if any(path.endswith(ext) for ext in STATIC_EXTENSIONS):
            static_assets.append(record)
            continue

        if status not in (200, 304) or not ua or not VALID_PAGE_RE.match(path):
            continue

        norm_path = "/" if path == "/index.html" else path
        ts_utc = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
        ts_est = ts_utc.astimezone(EST_TZ)
        day_key = ts_est.strftime("%Y-%m-%d")

        record["norm_path"] = norm_path
        record["ts_est"] = ts_est
        human_visits.append(record)

        by_day_ips[day_key].add(ip)
        by_day_views[day_key] += 1
        by_day_pages[day_key][norm_path] += 1

        ref = http_req.get("referer", "").split("?")[0]
        if ref and "connectionsassistant.com" not in ref and "connections-assistant-74f96" not in ref:
            referrers[ref] += 1

        age_minutes = (now_utc - ts_utc).total_seconds() / 60.0
        if age_minutes <= 60.0:
            live_60m.append(record)

    return {
        "human_visits": human_visits,
        "live_60m": sorted(live_60m, key=lambda r: r["ts_est"], reverse=True),
        "googlebot_requests": googlebot_requests,
        "other_crawlers": other_crawlers,
        "vulnerability_scanners": vulnerability_scanners,
        "static_assets": static_assets,
        "by_day_ips": by_day_ips,
        "by_day_views": by_day_views,
        "by_day_pages": by_day_pages,
        "referrers": referrers,
    }


def print_report(
    stats: dict,
    history: dict,
    time_label: str,
    now_est: datetime,
    raw_count: int,
    show_all_history: bool,
) -> None:
    """Print formatted executive, live, geographic, referrer, and historical tables."""
    human_visits = stats["human_visits"]
    live_60m = stats["live_60m"]
    unique_human_ips = {r["ip"] for r in human_visits}
    page_counter = Counter(r["norm_path"] for r in human_visits)
    geo_counter = Counter(
        f"{r['city']}, {r['country']}"
        for r in human_visits
        if r["city"] != "Unknown" or r["country"] != "??"
    )

    print("\n" + "=" * 72)
    print("  CONNECTIONSASSISTANT.COM — LIVE & HISTORICAL VISITOR TELEMETRY")
    print("=" * 72)
    print("  Target Domain:   https://connectionsassistant.com")
    print(f"  Reporting Range: {time_label}")
    print(f"  Query Time:      {now_est.strftime('%Y-%m-%d %I:%M:%S %p EST')}")
    print("=" * 72)
    print(f"[✓] Retrieved {raw_count:,} projected web log entries.\n")

    print("📈 EXECUTIVE TRAFFIC SUMMARY (STRICT HUMAN 200/304 HTML VISITS)")
    print("-" * 72)
    print(f"  • Unique Human Visitors:      {len(unique_human_ips):,} users")
    print(f"  • Total Human Page Views:     {len(human_visits):,} views")
    print(f"  • Live Visitors (Last 60m):   {len({r['ip'] for r in live_60m}):,} users ({len(live_60m):,} views)")
    if stats["googlebot_requests"] or stats["other_crawlers"] or stats["vulnerability_scanners"]:
        print(f"  • Googlebot Search Crawls:    {len(stats['googlebot_requests']):,} requests")
        print(f"  • Other Search/SEO Crawlers:  {len(stats['other_crawlers']):,} requests")
        print(f"  • Blocked / 404 Bot Scans:    {len(stats['vulnerability_scanners']):,} probes")
    print("-" * 72)

    print("\n🟢 LIVE VISITORS (LAST 60 MINUTES)")
    if live_60m:
        for r in live_60m[:15]:
            ts_fmt = r["ts_est"].strftime("%I:%M:%S %p EST")
            loc = f"{r['city']}, {r['country']}"
            print(f"  • {ts_fmt} | {r['norm_path']:<28} | {loc}")
    else:
        print("  (No human page views in the past 60 minutes)")

    print("\n📄 MOST POPULAR PAGES (HUMAN VISITORS):")
    if page_counter:
        for page, views in page_counter.most_common(10):
            label = "Homepage / Hints (/)" if page == "/" else page
            print(f"  • {label:<36} : {views:>5} views")
    else:
        print("  (No direct page visits recorded in this slice)")

    print("\n🌍 VISITOR GEOGRAPHY (TOP LOCATIONS):")
    if geo_counter:
        for loc, count in geo_counter.most_common(10):
            print(f"  • {loc:<36} : {count:>5} visits")
    else:
        print("  (No geo metadata)")

    if stats["referrers"]:
        print("\n🔗 EXTERNAL REFERRERS / TRAFFIC SOURCES:")
        for ref, count in stats["referrers"].most_common(8):
            print(f"  • {ref:<42} : {count:>4} visits")

    days_map = history.get("days", {})
    sorted_days = sorted(days_map.keys())
    display_days = sorted_days if show_all_history else sorted_days[-14:]

    print(f"\n📅 HISTORICAL DAILY VISITORS ({len(sorted_days)} days archived in {HISTORY_FILE.name})")
    print("-" * 72)
    if display_days:
        for day_key in display_days:
            rec = days_map[day_key]
            uv = int(rec.get("unique_visitors", 0))
            pv = int(rec.get("pageviews", 0))
            bar = "█" * min(32, max(1, round(uv / 4)))
            print(f"  {day_key} | {uv:>4} unique | {pv:>5} views | {bar}")
    else:
        print("  (No archived days yet — run `python check_traffic.py --days 30` to backfill)")
    print("=" * 72 + "\n")


def main() -> None:
    args = parse_args()
    now_utc = datetime.now(timezone.utc)
    now_est = now_utc.astimezone(EST_TZ)

    if args.days > 0:
        start_dt = now_utc - timedelta(days=args.days)
        time_label = f"Past {args.days} Day(s) (Since {start_dt.astimezone(EST_TZ).strftime('%b %d, %Y %I:%M %p EST')})"
        status_200_only = True
    else:
        midnight_est = now_est.replace(hour=0, minute=0, second=0, microsecond=0)
        start_dt = midnight_est.astimezone(timezone.utc)
        time_label = f"Today, {now_est.strftime('%A, %b %d, %Y')} (Since 12:00 AM EST)"
        status_200_only = False

    since_iso = start_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = fetch_logs(since_iso, limit=args.limit, status_200_only=status_200_only)
    stats = classify_entries(entries, now_utc)
    history = merge_and_save_history(
        stats["by_day_ips"],
        stats["by_day_views"],
        stats["by_day_pages"],
        now_est,
    )
    print_report(
        stats,
        history,
        time_label,
        now_est,
        len(entries),
        show_all_history=(args.history or args.days > 0),
    )


if __name__ == "__main__":
    main()
