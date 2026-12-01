import urllib.request

urls = [
    "https://connectionsassistant.com/",
    "https://connectionsassistant.com/breakdowns.html",
    "https://connectionsassistant.com/strategy.html",
    "https://connectionsassistant.com/faq.html",
    "https://connectionsassistant.com/about.html",
]

print("=== LIVE PRODUCTION VERIFICATION ===")
for u in urls:
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            content = resp.read().decode("utf-8", errors="ignore")
            has_canon = 'rel="canonical"' in content
            has_og = 'property="og:title"' in content
            has_schema = 'application/ld+json' in content
            print(f"{u:48} | HTTP {resp.status} | Canonical: {has_canon} | OG: {has_og} | Schema: {has_schema}")
    except Exception as e:
        print(f"{u:48} | ERROR: {e}")
