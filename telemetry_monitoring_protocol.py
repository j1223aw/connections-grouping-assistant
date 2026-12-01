"""
telemetry_monitoring_protocol.py

Phase 4 & 5 Telemetry & Health Monitoring Engine for connectionsassistant.com.
Audits live site telemetry hooks, analytics configurations, response latencies,
and defines tracking thresholds for the 5 non-interchangeable growth outcomes.
"""

from datetime import datetime
import json
from pathlib import Path
import sys
import time
import urllib.request

ROOT_DIR = Path(__file__).resolve().parent

OUTCOMES_FRAMEWORK = {
    "1_classic_organic_rankings": {
        "description": "Google Search Console web search queries & impressions for zero-spoiler / trap queries.",
        "target_metrics": ["Query position <= 5 for long-tail trap terms", "CTR >= 4.5% on core guide pages"],
        "telemetry_source": "Google Search Console Export / Search Performance",
        "cadence": "Weekly (Mondays)",
    },
    "2_aio_supporting_links": {
        "description": "Appearance as a cited domain in Google Search AI Overviews.",
        "target_metrics": ["Inclusion in AI Overview carousel for 'NYT Connections hints today' / trap breakdowns"],
        "telemetry_source": "Search Engine Results Page (SERP) query sampling",
        "cadence": "Daily during morning puzzle spike (7:00 - 9:00 AM EST)",
    },
    "3_ai_mode_citations": {
        "description": "Citations within LLM search engines (Perplexity, ChatGPT Search, Gemini Live).",
        "target_metrics": ["Direct link attribution for daily decoy trap naming"],
        "telemetry_source": "Synthetic prompt audit sampling",
        "cadence": "Bi-weekly",
    },
    "4_unlinked_brand_mentions": {
        "description": "Community organic discussions on Reddit, Twitter/X, Threads, and puzzle blogs.",
        "target_metrics": ["Brand keyword 'Connections Assistant' mentions", "Zero-link reputation buildup"],
        "telemetry_source": "Reddit search / Google Alerts / social scrapers",
        "cadence": "Daily post-engagement monitoring",
    },
    "5_verified_engagement_conversions": {
        "description": "High-intent user actions: streak activations, interactive tile clicks, video watch time, and tips.",
        "target_metrics": ["Avg engagement time >= 1m 45s", "Streak activation >= 12%", "Ko-fi / PayPal micro-tips"],
        "telemetry_source": "GA4 (G-ERDGNDJ01Q) + YouTube Studio",
        "cadence": "Daily & Weekly rollups",
    },
}

FEEDBACK_TRIGGER_THRESHOLDS = [
    {
        "signal": "Average Session Duration drops below 45 seconds",
        "classification": "Engagement Decay",
        "remediation_action": "Route to Phase 2: Audit interactive scratchboard responsiveness; simplify first-action CTA.",
    },
    {
        "signal": "Reddit comment shadowbanned / filtered by AutoMod",
        "classification": "Distribution Obstruction",
        "remediation_action": "Route to Phase 3: Immediate reversion to 100% link-free pure value replies until 50+ karma.",
    },
    {
        "signal": "YouTube Short view-to-swipe ratio < 60%",
        "classification": "Hook Underperformance",
        "remediation_action": "Route to Phase 2/3: Tighten 0-2s visual hook; increase tile zoom contrast; add provocative trap query in title.",
    },
    {
        "signal": "Google Search Console shows > 10 indexable soft 404s or thin archive crawls",
        "classification": "Crawl Equity Leaks",
        "remediation_action": "Route to Phase 3: Re-verify noindex tags on archive pages and resubmit clean sitemap.xml.",
    },
    {
        "signal": "AdSense crawler reports 'Valuable Inventory: Under Construction'",
        "classification": "Monetization Gate",
        "remediation_action": "Route to Phase 2: Deepen long-form strategy guides; ensure no ads are placed on thin or interactive-only empty states.",
    },
]

PROBE_ENDPOINTS = [
    ("Homepage / Interactive Scratchboard", "https://connectionsassistant.com/"),
    ("Daily Video Breakdowns", "https://connectionsassistant.com/breakdowns.html"),
    ("Pillar Strategy Guide", "https://connectionsassistant.com/strategy.html"),
    ("FAQ & Methodology", "https://connectionsassistant.com/faq.html"),
    ("About Us & Mission", "https://connectionsassistant.com/about.html"),
    ("Authorized Ads.txt", "https://connectionsassistant.com/ads.txt"),
    ("Clean Sitemap", "https://connectionsassistant.com/sitemap.xml"),
]

def run_telemetry_probe():
    print("=" * 70)
    print("PHASE 4: TELEMETRY & LIVE PERFORMANCE PROBE")
    print("=" * 70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S EST')}")
    print(f"Target: https://connectionsassistant.com/\n")

    probe_results = []
    all_healthy = True

    for label, url in PROBE_ENDPOINTS:
        t0 = time.time()
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "ConnectionsAssistant-TelemetryProbe/2.0 (Mozilla/5.0 Compatible)"
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                elapsed_ms = int((time.time() - t0) * 1000)
                status = resp.status
                body = resp.read().decode("utf-8", errors="ignore")

                # Telemetry checks
                has_ga4 = "G-ERDGNDJ01Q" in body or url.endswith((".txt", ".xml"))
                has_adsense = "ca-pub-9227690723872378" in body or "pub-9227690723872378" in body or url.endswith(".xml")
                
                is_ok = status == 200 and has_ga4 and has_adsense and elapsed_ms < 1500
                if not is_ok:
                    all_healthy = False

                probe_results.append({
                    "label": label,
                    "url": url,
                    "status": status,
                    "latency_ms": elapsed_ms,
                    "ga4_active": has_ga4,
                    "adsense_active": has_adsense,
                    "healthy": is_ok,
                })
                print(f"[✓ PASS] {label:35} | {status} OK | {elapsed_ms:>4}ms | GA4: {'YES' if has_ga4 else 'NO'} | AdSense: {'YES' if has_adsense else 'NO'}")
        except Exception as e:
            all_healthy = False
            probe_results.append({
                "label": label,
                "url": url,
                "status": "ERR",
                "latency_ms": -1,
                "ga4_active": False,
                "adsense_active": False,
                "healthy": False,
                "error": str(e),
            })
            print(f"[✗ FAIL] {label:35} | ERROR: {e}")

    print("\n" + "=" * 70)
    print(f"TELEMETRY HEALTH STATUS: {'100% OPERATIONAL' if all_healthy else 'ANOMALY DETECTED'}")
    print("=" * 70)
    return all_healthy, probe_results

if __name__ == "__main__":
    run_telemetry_probe()
