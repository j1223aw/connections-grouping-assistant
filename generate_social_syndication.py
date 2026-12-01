"""
generate_social_syndication.py

Phase 4B: Omni-Channel Social Syndication & Growth Loopback Engine.
Generates platform-tailored, zero-spoiler copy, streak-protection framing,
and automated loopback funnels across all 6 core social channels:
1. Reddit (Daily Discussion Thread Spoiler Shield & Bio Loopback)
2. X / Twitter (4-Tweet Progressive Clue Thread & Card Link)
3. Facebook Groups / Page (Discussion Hook Post + 1st Comment Link Funnel)
4. Threads & Bluesky (Conversational Trap Warning & Direct Card Link)
5. TikTok / Instagram Reels (High-Retention Audio Cue & Bio CTA)
6. Family / SMS / Discord Group Chats (Senior-Friendly Morning Challenge + Board)
"""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_PUZZLE_FILE = BASE_DIR / "daily_puzzle.json"
OUTPUT_SOCIALS_DIR = BASE_DIR / "output_socials"
OUTPUT_SOCIALS_DIR.mkdir(parents=True, exist_ok=True)


def format_ordinal(n: int) -> str:
    if 11 <= (n % 100) <= 13:
        suffix = "th"
    else:
        suffix = ["th", "st", "nd", "rd", "th"][min(n % 10, 4)]
    return f"{n}{suffix}"


def generate_omni_social_package(puzzle_path: Path | None = None) -> dict:
    """Generate platform-tailored social copy and loopback funnels for today's puzzle."""
    p_path = puzzle_path or DEFAULT_PUZZLE_FILE
    if not p_path.exists():
        raise FileNotFoundError(f"Puzzle file not found: {p_path}")

    data = json.loads(p_path.read_text(encoding="utf-8"))
    pdate = data.get("date", "Today")
    pid = str(data.get("id", data.get("puzzle_number", "")))

    try:
        dt = datetime.strptime(pdate, "%Y-%m-%d")
        day_of_week = dt.strftime("%A")
        full_date = f"{day_of_week}, {dt.strftime('%B')} {format_ordinal(dt.day)}"
        short_date = f"{dt.strftime('%b')} {dt.day}"
    except Exception:
        day_of_week = "Today"
        full_date = pdate
        short_date = pdate

    categories = data.get("categories", [])
    y = categories[0] if len(categories) > 0 else {}
    g = categories[1] if len(categories) > 1 else {}
    b = categories[2] if len(categories) > 2 else {}
    p = categories[3] if len(categories) > 3 else {}

    y_title = y.get("title", "TIER 1")
    g_title = g.get("title", "TIER 2")
    b_title = b.get("title", "TIER 3")
    p_title = p.get("title", "TIER 4")

    y_words = y.get("words", [])
    g_words = g.get("words", [])
    b_words = b.get("words", [])
    p_words = p.get("words", [])

    from generate_masterclass_thumbnail import TRAPS_BY_DATE
    trap = TRAPS_BY_DATE.get(
        pdate,
        {
            "title": 'The Sneaky Cross-Tier Decoy Trap',
            "subtitle": "Watch out for words that tempt an immediate grouping across multiple tiers:",
            "words": [y_words[0], g_words[0], b_words[0], p_words[0]] if len(y_words) > 0 else ["DECOY 1", "DECOY 2", "DECOY 3", "DECOY 4"],
        },
    )
    decoy_str = ", ".join(trap["words"])

    SITE_URL = "https://connectionsassistant.com/"
    BREAKDOWNS_URL = "https://connectionsassistant.com/breakdowns.html"

    # =========================================================================
    # 1. REDDIT DISPATCH (Zero-Link Body, Spoiler Shield, Profile Loopback)
    # =========================================================================
    reddit_copy = f"""**NYT Connections #{pid} — {full_date} | Gentle Hints & Trap Warning**

⚠️ **Sneaky Decoy Alert:** Watch out for **{decoy_str}**! These four words look like an obvious grouping, but they actually cross multiple tiers. Do not burn an early guess!

Here are progressive, spoiler-shielded nudges:

* 🟨 **Yellow (Direct Synonyms):** >!{y_title}!< — Think about: >!{y_words[0]} and {y_words[1]}!<.
* 🟩 **Green (Contextual Link):** >!{g_title}!< — Think about: >!{g_words[0]} and {g_words[1]}!<.
* 🟦 **Blue (Trivia & Patterns):** >!{b_title}!< — Think about: >!{b_words[0]} and {b_words[1]}!<.
* 🟪 **Purple (Lateral Wordplay):** >!{p_title}!< — Think about: >!{p_words[0]} and {p_words[1]}!<.

*(Tip: If you're down to 1 or 2 guesses, practice your candidate groupings on a zero-spoiler copy/paste scratchboard first. Link in profile bio to protect your streak!)*
"""

    # =========================================================================
    # 2. X / TWITTER THREAD (4-Tweet Progressive Funnel)
    # =========================================================================
    twitter_copy = f"""--- TWEET 1/4 (HOOK & DECOY TRAP) ---
🚨 NYT Connections #{pid} ({short_date}) Streak Alert!

Before you burn your 4 guesses on what looks like an obvious set:
⚠️ BEWARE OF: {decoy_str}

These words tempt an immediate cross-tier trap. Every single one belongs to a completely different color tier!

Thread with gentle hints below 👇

--- TWEET 2/4 (YELLOW & GREEN HINTS) ---
🟨 YELLOW (Easiest): Words that share direct, literal synonyms or actions.
Clue: {y_title.title()}

🟩 GREEN (Medium): Real-world shared context or setting.
Clue: {g_title.title()}

Don't let the purple decoy pull you off track!

--- TWEET 3/4 (BLUE & PURPLE LATERAL CLUES) ---
🟦 BLUE (Challenging): Trivia or compound word patterns.
Clue: {b_title.title()}

🟪 PURPLE (Trickiest): Today's signature lateral mechanic / wordplay.
Clue: {p_title.title()}

--- TWEET 4/4 (LOOPBACK CTA) ---
Down to 1 guess? Don't break your streak!

Test candidate 4-word sets risk-free on our free Zero-Spoiler Scratchboard (1-click fill today's 16 words):
👉 {SITE_URL}

Full 16-word breakdown & video guide:
📖 {BREAKDOWNS_URL}

#NYTConnections #ConnectionsHints #WordPuzzle
"""

    # =========================================================================
    # 3. FACEBOOK (Group/Page Post + 1st Comment Loopback Funnel)
    # =========================================================================
    fb_post = f"""🧩 NYT Connections #{pid} Discussion — {full_date}

Good morning Connections solvers! How did today's board treat your streak? ☕

⚠️ TODAY'S DECOY TRAP:
Watch out for {decoy_str}! They look like they belong together right off the bat, but it's a classic red herring crossing multiple difficulty tiers.

GENTLE NUDGES (No Spoilers):
🟨 Yellow: {y_title}
🟩 Green: {g_title}
🟦 Blue: {b_title}
🟪 Purple: {p_title}

Which tier gave you the most trouble today? Did you spot Purple early, or did it come down to your final guess?

👇 (Check the first comment below for a free practice board where you can test groups without burning your 4 NYT guesses!)
"""

    fb_first_comment = f"""👉 Test candidate groups risk-free before guessing on NYT:
Free Copy/Paste Practice Board: {SITE_URL}
Full 16-word meanings & origin guide: {BREAKDOWNS_URL}
"""

    # =========================================================================
    # 4. THREADS & BLUESKY (Conversational Micro-Post)
    # =========================================================================
    threads_copy = f"""NYT Connections #{pid} ({short_date}) was sneaky today! 🧩

If you're staring at the board and tempted by {decoy_str}, PAUSE! It's a cross-tier red herring.

Gentle clues:
🟨 {y_title}
🟩 {g_title}
🟦 {b_title}
🟪 {p_title}

Down to your last guess? Practice risk-free on our free zero-spoiler board before you submit: {SITE_URL}

#NYTConnections #WordPuzzles #ConnectionsHints
"""

    # =========================================================================
    # 5. TIKTOK / INSTAGRAM REELS (High-Energy Hook & Audio Cue)
    # =========================================================================
    tiktok_copy = f"""Did today's Purple category break your Connections streak? 😳 NYT Connections #{pid} ({short_date}) walkthrough & trap breakdown!

Watch out for {decoy_str} — it's a 4-color rainbow trap!

Category hints:
🟨 {y_title}
🟩 {g_title}
🟦 {b_title}
🟪 {p_title}

🔗 Practice today's 16 words risk-free on our Zero-Spoiler Scratchboard (Link in bio)!

#NYTConnections #Connections #ConnectionsHints #WordPuzzle #BrainTeaser #KeepSharp #Puzzles
"""

    # =========================================================================
    # 6. FAMILY / SMS / DISCORD GROUP CHATS (Senior-Friendly Morning Challenge)
    # =========================================================================
    try:
        from render_family_board import generate_family_message
        family_copy = generate_family_message(data) + "\n"
    except Exception:
        family_copy = f"""Good morning! ☕ Here is today's NYT Connections morning puzzle (#{pid} - {short_date})!

Attached is today's clean board. Watch out for {decoy_str} — it's today's sneaky trap!

If you want to practice grouping today's words without using up your 4 guesses:
https://connectionsassistant.com/

Let me know how many guesses it took you! Happy puzzling! 🧩
"""

    # Write files to output_socials/
    (OUTPUT_SOCIALS_DIR / "reddit_dispatch.txt").write_text(reddit_copy, encoding="utf-8")
    (OUTPUT_SOCIALS_DIR / "twitter_thread.txt").write_text(twitter_copy, encoding="utf-8")
    (OUTPUT_SOCIALS_DIR / "facebook_post.txt").write_text(fb_post, encoding="utf-8")
    (OUTPUT_SOCIALS_DIR / "facebook_first_comment.txt").write_text(fb_first_comment, encoding="utf-8")
    (OUTPUT_SOCIALS_DIR / "threads_bluesky_post.txt").write_text(threads_copy, encoding="utf-8")
    (OUTPUT_SOCIALS_DIR / "tiktok_ig_caption.txt").write_text(tiktok_copy, encoding="utf-8")
    (OUTPUT_SOCIALS_DIR / "family_chat_message.txt").write_text(family_copy, encoding="utf-8")

    manifest = {
        "puzzle_id": pid,
        "date": pdate,
        "generated_at": datetime.now().isoformat(),
        "channels": {
            "reddit": {
                "file": "reddit_dispatch.txt",
                "char_count": len(reddit_copy),
                "loopback": "Profile bio link / Zero-link body",
            },
            "twitter_x": {
                "file": "twitter_thread.txt",
                "char_count": len(twitter_copy),
                "loopback": SITE_URL,
            },
            "facebook": {
                "post_file": "facebook_post.txt",
                "comment_file": "facebook_first_comment.txt",
                "loopback": SITE_URL,
            },
            "threads_bluesky": {
                "file": "threads_bluesky_post.txt",
                "char_count": len(threads_copy),
                "loopback": SITE_URL,
            },
            "tiktok_instagram": {
                "file": "tiktok_ig_caption.txt",
                "char_count": len(tiktok_copy),
                "loopback": "Bio link",
            },
            "family_sms_discord": {
                "file": "family_chat_message.txt",
                "asset": "todays_family_board.png",
                "loopback": SITE_URL,
            },
        },
    }

    manifest_path = OUTPUT_SOCIALS_DIR / "social_syndication_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print(f"[✓] Omni-Channel Social Syndication package generated successfully in {OUTPUT_SOCIALS_DIR.name}/:")
    print("    - reddit_dispatch.txt")
    print("    - twitter_thread.txt")
    print("    - facebook_post.txt & facebook_first_comment.txt")
    print("    - threads_bluesky_post.txt")
    print("    - tiktok_ig_caption.txt")
    print("    - family_chat_message.txt")
    print("    - social_syndication_manifest.json")

    return manifest


def main():
    parser = argparse.ArgumentParser(description="Generate Omni-Channel Social Syndication Package")
    parser.add_argument("--puzzle-file", type=str, default=str(DEFAULT_PUZZLE_FILE), help="Path to puzzle JSON")
    args = parser.parse_args()

    target_file = Path(args.puzzle_file)
    generate_omni_social_package(target_file)


if __name__ == "__main__":
    main()
