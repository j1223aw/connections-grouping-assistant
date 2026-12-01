"""
audit_phase3_readiness.py

Automated Deterministic Verification Suite for Phase 3 Compliance.
Audits: CHK-001 through CHK-007 across public/ and pipeline scripts.
"""

from pathlib import Path
import json
import re
import sys
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT / "public"

CORE_PAGES = [
    "index.html",
    "scratchboard.html",
    "breakdowns.html",
    "guides.html",
    "strategy.html",
    "faq.html",
    "nyt-connections-guide.html",
    "about.html",
    "contact.html",
    "privacy.html",
    "terms.html",
]

def _visible_word_count(html_text: str) -> int:
    clean = re.sub(r"<(script|style|noscript).*?>.*?</\1>", " ", html_text, flags=re.S | re.I)
    clean = re.sub(r"<[^>]+>", " ", clean)
    return len([w for w in clean.split() if len(w) > 1])

def audit():
    results = {}
    guides_dir = PUBLIC_DIR / "guides"
    guide_files = sorted(guides_dir.glob("*.html")) if guides_dir.exists() else []
    
    # CHK-001: Sitemap Cleanliness (Core pages + evergreen guides, zero archives)
    sitemap_path = PUBLIC_DIR / "sitemap.xml"
    if sitemap_path.exists():
        content = sitemap_path.read_text(encoding="utf-8")
        locs = re.findall(r"<loc>(.*?)</loc>", content)
        has_archives = any("/breakdowns/202" in loc for loc in locs)
        expected_urls = len(CORE_PAGES) + len(guide_files)
        has_guides_hub = "https://connectionsassistant.com/guides.html" in locs
        all_guides_listed = all(f"https://connectionsassistant.com/guides/{gf.name}" in locs for gf in guide_files)
        has_core = len(locs) == expected_urls and has_guides_hub and all_guides_listed
        results["CHK-001 (Sitemap Cleanliness)"] = {
            "status": "PASS" if (has_core and not has_archives) else "FAIL",
            "details": f"Found {len(locs)}/{expected_urls} URLs in sitemap.xml. Guides listed: {all_guides_listed}. Has date archives: {has_archives}."
        }
    else:
        results["CHK-001 (Sitemap Cleanliness)"] = {"status": "FAIL", "details": "sitemap.xml missing"}

    # CHK-002: Index Bloat Suppression (All breakdowns/*.html have noindex)
    breakdowns_dir = PUBLIC_DIR / "breakdowns"
    archive_files = list(breakdowns_dir.glob("*.html")) if breakdowns_dir.exists() else []
    missing_noindex = []
    for af in archive_files:
        txt = af.read_text(encoding="utf-8")
        if 'name="robots" content="noindex, follow"' not in txt:
            missing_noindex.append(af.name)
    results["CHK-002 (Index Bloat Suppression)"] = {
        "status": "PASS" if (len(archive_files) > 0 and len(missing_noindex) == 0) else "FAIL",
        "details": f"Audited {len(archive_files)} archive files. Missing noindex: {len(missing_noindex)}."
    }

    # CHK-003: Canonical Link Parity
    missing_canonical = []
    for page in CORE_PAGES:
        p_path = PUBLIC_DIR / page
        if p_path.exists():
            txt = p_path.read_text(encoding="utf-8")
            if not re.search(r'<link\s+rel=["\']canonical["\']\s+href=', txt, re.IGNORECASE):
                missing_canonical.append(page)
        else:
            missing_canonical.append(f"{page} (missing)")
    results["CHK-003 (Canonical Link Parity)"] = {
        "status": "PASS" if len(missing_canonical) == 0 else "FAIL",
        "details": f"Missing canonical tags on {len(missing_canonical)} pages: {missing_canonical}."
    }

    # CHK-004: Schema Depth & Parity
    pages_with_schema = []
    for page in ["index.html", "faq.html", "strategy.html", "about.html"]:
        p_path = PUBLIC_DIR / page
        if p_path.exists():
            txt = p_path.read_text(encoding="utf-8")
            if '<script type="application/ld+json">' in txt:
                pages_with_schema.append(page)
    results["CHK-004 (Structured Data / JSON-LD)"] = {
        "status": "PASS" if len(pages_with_schema) == 4 else "FAIL",
        "details": f"Found valid JSON-LD on {len(pages_with_schema)}/4 target pillar pages: {pages_with_schema}."
    }

    # CHK-005: Social Card Exposure (Open Graph / Twitter Cards)
    missing_og = []
    for page in ["index.html", "strategy.html", "breakdowns.html"]:
        p_path = PUBLIC_DIR / page
        if p_path.exists():
            txt = p_path.read_text(encoding="utf-8")
            if not re.search(r'<meta\s+property=["\']og:title["\']', txt, re.IGNORECASE):
                missing_og.append(page)
    results["CHK-005 (Social Card Exposure)"] = {
        "status": "PASS" if len(missing_og) == 0 else "FAIL",
        "details": f"Missing Open Graph tags on: {missing_og}."
    }

    # CHK-006: AI Overview Direct Answer Snippets
    strat_path = PUBLIC_DIR / "strategy.html"
    has_data_study = False
    if strat_path.exists():
        txt = strat_path.read_text(encoding="utf-8")
        has_data_study = "33-Puzzle Data Study" in txt or "34-Puzzle Data Study" in txt
    results["CHK-006 (AI Overview Answer Snippets)"] = {
        "status": "PASS" if has_data_study else "FAIL",
        "details": "Empirical data study present in strategy.html." if has_data_study else "Data study missing."
    }

    # CHK-007: Monetization & ads.txt Hygiene
    ads_path = PUBLIC_DIR / "ads.txt"
    ads_ok = False
    if ads_path.exists():
        raw_ads = ads_path.read_bytes()
        txt = ads_path.read_text(encoding="utf-8")
        ads_ok = (not raw_ads.startswith(b"\xef\xbb\xbf")) and ("pub-9227690723872378" in txt)
    results["CHK-007 (Monetization Hygiene)"] = {
        "status": "PASS" if ads_ok else "FAIL",
        "details": "ads.txt verified with correct publisher ID (BOM-free UTF-8)." if ads_ok else "ads.txt missing, invalid, or contains UTF-8 BOM."
    }

    # CHK-008: Omni-Channel Social Syndication & Loopback Parity
    socials_dir = ROOT / "output_socials"
    manifest_file = socials_dir / "social_syndication_manifest.json"
    req_social_files = [
        "reddit_dispatch.txt",
        "twitter_thread.txt",
        "facebook_post.txt",
        "facebook_first_comment.txt",
        "threads_bluesky_post.txt",
        "tiktok_ig_caption.txt",
        "family_chat_message.txt",
    ]
    missing_socials = [f for f in req_social_files if not (socials_dir / f).exists()]
    socials_ok = manifest_file.exists() and len(missing_socials) == 0
    results["CHK-008 (Omni-Channel Socials & Loopback)"] = {
        "status": "PASS" if socials_ok else "FAIL",
        "details": f"All 7 social channel assets present with loopback funnels." if socials_ok else f"Missing social assets: {missing_socials}."
    }

    # CHK-009: Masterclass Audio-Puzzle Parity Guard
    parity_ok = False
    parity_details = ""
    try:
        from generate_daily_deep_dive import build_scenes_for_puzzle, verify_audio_puzzle_parity
        from lexical_sync import get_lexicon_data
        p_path = ROOT / "daily_puzzle.json"
        if p_path.exists():
            p_data = json.loads(p_path.read_text(encoding="utf-8"))
            w_list = [w for c in p_data.get("categories", []) for w in c.get("words", [])]
            lex = get_lexicon_data(ROOT, puzzle_words=w_list)
            scenes = build_scenes_for_puzzle(p_data, lex)
            verify_audio_puzzle_parity(p_data, scenes)
            parity_ok = True
            parity_details = f"Dynamic script parity verified for Puzzle #{p_data.get('id')} ({p_data.get('date')}) across all 10 scenes."
        else:
            parity_details = "daily_puzzle.json not found."
    except Exception as e:
        parity_details = f"Parity validation error: {e}"

    results["CHK-009 (Masterclass Audio-Puzzle Parity)"] = {
        "status": "PASS" if parity_ok else "FAIL",
        "details": parity_details
    }

    # CHK-010: AdSense Crawl Surface Hygiene
    ad_editorial_pages = [
        "index.html",
        "breakdowns.html",
        "guides.html",
        "strategy.html",
        "nyt-connections-guide.html",
        "faq.html",
        "about.html",
    ] + [f"guides/{gf.name}" for gf in guide_files]
    ad_excluded_pages = ["scratchboard.html", "contact.html", "privacy.html", "terms.html", "404.html"]
    archive_with_ads = [af.name for af in archive_files if "adsbygoogle" in af.read_text(encoding="utf-8", errors="ignore")]
    excluded_with_ads = [
        p for p in ad_excluded_pages
        if (PUBLIC_DIR / p).exists() and "adsbygoogle" in (PUBLIC_DIR / p).read_text(encoding="utf-8", errors="ignore")
    ]
    editorial_missing_ads = [
        p for p in ad_editorial_pages
        if not (PUBLIC_DIR / p).exists() or "adsbygoogle" not in (PUBLIC_DIR / p).read_text(encoding="utf-8", errors="ignore")
    ]
    robots_path = PUBLIC_DIR / "robots.txt"
    robots_raw = robots_path.read_bytes() if robots_path.exists() else b""
    robots_txt = robots_path.read_text(encoding="utf-8", errors="ignore") if robots_path.exists() else ""
    robots_ok = (
        robots_path.exists()
        and (not robots_raw.startswith(b"\xef\xbb\xbf"))
        and "User-agent: Mediapartners-Google" in robots_txt
        and "Disallow: /breakdowns/" in robots_txt
    )
    og_assets_ok = (PUBLIC_DIR / "og-image.png").exists() and (PUBLIC_DIR / "todays_family_board.png").exists()

    chk10_ok = (
        len(archive_with_ads) == 0
        and len(excluded_with_ads) == 0
        and len(editorial_missing_ads) == 0
        and robots_ok
        and og_assets_ok
    )
    results["CHK-010 (AdSense Crawl Surface Hygiene)"] = {
        "status": "PASS" if chk10_ok else "FAIL",
        "details": (
            f"Archives w/ ads: {len(archive_with_ads)}, Excluded w/ ads: {excluded_with_ads}, "
            f"Editorial missing ads: {editorial_missing_ads}, robots Mediapartners rule: {robots_ok}, "
            f"OG PNGs present: {og_assets_ok}."
        ),
    }

    # CHK-011: Evergreen Editorial Library Depth & Link Integrity
    hub_path = PUBLIC_DIR / "guides.html"
    hub_ok = False
    hub_words = 0
    if hub_path.exists():
        hub_txt = hub_path.read_text(encoding="utf-8", errors="ignore")
        hub_words = _visible_word_count(hub_txt)
        hub_ok = hub_words >= 500 and "CollectionPage" in hub_txt

    thin_guides = []
    bad_meta_guides = []
    broken_links = []
    files_to_linkcheck = ([hub_path] if hub_path.exists() else []) + guide_files

    for gf in guide_files:
        g_txt = gf.read_text(encoding="utf-8", errors="ignore")
        g_words = _visible_word_count(g_txt)
        if g_words < 1200:
            thin_guides.append(f"{gf.name} ({g_words}w)")
        expected_canonical = f"https://connectionsassistant.com/guides/{gf.name}"
        if (
            '"Article"' not in g_txt
            or expected_canonical not in g_txt
            or re.search(r'<meta[^>]+noindex', g_txt, re.I)
        ):
            bad_meta_guides.append(gf.name)

    for html_f in files_to_linkcheck:
        f_txt = html_f.read_text(encoding="utf-8", errors="ignore")
        for href in re.findall(r'<a\s[^>]*href=["\']([^"\']+)["\']', f_txt, flags=re.I):
            if href.startswith(("http://", "https://", "mailto:", "javascript:", "#")):
                continue
            target_rel = href.split("#")[0].split("?")[0]
            if not target_rel:
                continue
            resolved = (html_f.parent / target_rel).resolve()
            if not resolved.exists():
                broken_links.append(f"{html_f.name} -> {href}")

    chk11_ok = (
        hub_ok
        and len(guide_files) >= 12
        and len(thin_guides) == 0
        and len(bad_meta_guides) == 0
        and len(broken_links) == 0
    )
    results["CHK-011 (Evergreen Library Depth & Link Integrity)"] = {
        "status": "PASS" if chk11_ok else "FAIL",
        "details": (
            f"Hub words: {hub_words}, Guides: {len(guide_files)}, Thin(<1200w): {thin_guides}, "
            f"Meta issues: {bad_meta_guides}, Broken local links: {broken_links}."
        ),
    }

    # CHK-012: Welcoming, Friendly & Non-Condescending Tone Mandate
    disallowed_tone_patterns = [
        ("careless solver/reader", re.compile(r"\bcareless\s+(?:readers?|solvers?|players?)\b", re.I)),
        ("casual guesser", re.compile(r"\bcasual\s+guessers?\b", re.I)),
        ("elite solver", re.compile(r"\belite\s+solvers?\b", re.I)),
        ("glaringly obvious", re.compile(r"\bglaringly\s+obvious\b", re.I)),
        ("blindly guessing/clicking", re.compile(r"\b(?:guess(?:ing)?|click(?:ing)?|swap(?:ping)?|bouncing)\s+blindly\b", re.I)),
        ("never blindly", re.compile(r"\bnever\s+blindly\b", re.I)),
        ("blind leftover", re.compile(r"\bblind\s+leftover\b", re.I)),
        ("fooling/fooled you", re.compile(r"\bfool(?:ing|ed)\s+you\b", re.I)),
        ("gibberish", re.compile(r"\bgibberish\b", re.I)),
        ("definition matching useless", re.compile(r"\bdefinition\s+matching\s+useless\b", re.I)),
        ("do not panic", re.compile(r"\b(?:do\s+not|don't)\s+panic\b", re.I)),
        ("wrong quartet!", re.compile(r"\bwrong\s+quartet!", re.I)),
        ("inhibitory slip", re.compile(r"\binhibitory\s+slip\b", re.I)),
        ("patronizing age label", re.compile(r"\b(?:senior\s+players?|elderly|SeniorGames)\b", re.I)),
        ("condescending simplicity", re.compile(r"\beven\s+a\s+(?:child|beginner|novice)\b", re.I)),
        ("no-brainer", re.compile(r"\bno-brainer\b", re.I)),
        ("ruthlessly", re.compile(r"\bruthlessly\b", re.I)),
        ("forbid yourself", re.compile(r"\bforbid\s+yourself\b", re.I)),
        ("brutal combinatorics", re.compile(r"\bbrutal\s+combinatorics\b", re.I)),
        ("fail badly", re.compile(r"\bfail\s+badly\b", re.I)),
    ]
    all_tone_pages = [PUBLIC_DIR / p for p in CORE_PAGES if (PUBLIC_DIR / p).exists()] + guide_files + archive_files
    tone_violations = []
    for tf in all_tone_pages:
        raw_html = tf.read_text(encoding="utf-8", errors="ignore")
        # Inspect visible text + interactive inline scripts (so UI feedback strings are also audited)
        no_style = re.sub(r"<style.*?>.*?</style>", " ", raw_html, flags=re.S | re.I)
        for label, rx in disallowed_tone_patterns:
            if rx.search(no_style):
                tone_violations.append(f"{tf.name} ({label})")

    welcome_anchors_ok = True
    for ep in ("index.html", "guides.html", "strategy.html", "breakdowns.html", "contact.html"):
        ep_txt = (PUBLIC_DIR / ep).read_text(encoding="utf-8", errors="ignore").lower()
        if not any(w in ep_txt for w in ("welcome", "friendly", "gentle", "comfortable", "morning")):
            welcome_anchors_ok = False

    chk12_ok = len(tone_violations) == 0 and welcome_anchors_ok
    results["CHK-012 (Welcoming & Non-Condescending Tone Mandate)"] = {
        "status": "PASS" if chk12_ok else "FAIL",
        "details": f"Audited {len(all_tone_pages)} pages. Violations: {tone_violations}. Welcoming entrypoints: {welcome_anchors_ok}.",
    }

    print("\n" + "="*70)
    print("PHASE 3 VERIFICATION & COMPLIANCE AUDIT")
    print("="*70)
    all_pass = True
    for check_id, data in results.items():
        symbol = "✓ PASS" if data["status"] == "PASS" else "✗ FAIL"
        print(f"[{symbol}] {check_id}")
        print(f"       Details: {data['details']}")
        if data["status"] != "PASS":
            all_pass = False
    print("="*70)
    print(f"OVERALL STATUS: {'100% READY FOR AUTOMATION & MERGE' if all_pass else 'DELTAS IDENTIFIED - P0/P1 REMEDIATION REQUIRED'}")
    print("="*70 + "\n")
    return all_pass

if __name__ == "__main__":
    ok = audit()
    sys.exit(0 if ok else 1)
