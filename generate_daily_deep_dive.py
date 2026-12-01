"""
generate_daily_deep_dive.py

Daily Long-Form Masterclass & Word Guide Generator for NYT Connections.
Combines:
1. Daily Hints & Solutions.
2. The 4 Tiers Walkthrough (Direct Synonyms, Contextual Links, Trivia, and Lateral Mechanics).
3. The 16-Word Complete Guide: Definitions, Pronunciations, Word Origins, and Everyday Example Sentences.
4. British English Sub-Baritone Audio Calibration (en-GB-RyanNeural, pitch -8Hz, rate -2%, FFmpeg bass EQ).
5. 1080p 16:9 Widescreen Neo-Brutalist Visual Engine rendered with Playwright and hardware-accelerated with NVENC.
6. 100% Dynamic Ingestion & Strict Compile-Time Audio-Puzzle Parity Enforcement.
"""

import argparse
import asyncio
from datetime import datetime
import json
import os
from pathlib import Path
import subprocess
import sys
import edge_tts
from playwright.async_api import async_playwright

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output_masterclass"
TEMP_DIR = OUTPUT_DIR / "temp_deep_dive"
FINAL_VIDEO = OUTPUT_DIR / "today_deep_dive_masterclass.mp4"
METADATA_FILE = OUTPUT_DIR / "today_deep_dive_metadata.txt"
DEFAULT_PUZZLE_FILE = BASE_DIR / "daily_puzzle.json"

VOICE_NAME = "en-GB-RyanNeural"
VOICE_PITCH = "-8Hz"
VOICE_RATE = "-2%"
EQ_FILTER = "bass=g=3.5:f=110"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# Curated Lexicon fallback mapping for reference & backward compatibility
CURATED_LEXICON = {}

SLIDE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,700;9..144,900&family=Plus+Jakarta+Sans:wght@600;700;800&family=JetBrains+Mono:wght@700;800&display=swap');

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    width: 1920px;
    height: 1080px;
    background-color: #FAF8F5;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #1A1A1A;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 40px 64px;
    overflow: hidden;
  }

  header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    border: 3.5px solid #1A1A1A;
    border-radius: 16px;
    box-shadow: 0 6px 0 #1A1A1A;
    padding: 16px 32px;
  }
  .brand {
    font-family: 'Fraunces', serif;
    font-size: 28px;
    font-weight: 900;
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .brand-badge {
    background: #1A1A1A;
    color: #FFFFFF;
    font-size: 13px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 800;
    padding: 4px 10px;
    border-radius: 6px;
  }
  .act-pill {
    font-family: 'JetBrains Mono', monospace;
    font-size: 15px;
    font-weight: 800;
    background: #FEF9C3;
    border: 2.5px solid #1A1A1A;
    padding: 6px 18px;
    border-radius: 999px;
    box-shadow: 0 3px 0 #1A1A1A;
  }

  main {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    margin: 18px 0;
  }

  .scene-title {
    font-family: 'Fraunces', serif;
    font-size: 44px;
    font-weight: 900;
    line-height: 1.15;
    margin-bottom: 8px;
  }
  .scene-subtitle {
    font-size: 20px;
    color: #525252;
    font-weight: 600;
    margin-bottom: 22px;
  }

  /* Cards & Grid Containers */
  .grid-4x4 {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
  }
  .word-tile {
    background: #FFFFFF;
    border: 3px solid #1A1A1A;
    border-radius: 12px;
    box-shadow: 0 4px 0 #1A1A1A;
    padding: 18px;
    text-align: center;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 0.04em;
  }

  .lexicon-card-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 18px;
  }
  .lexicon-card {
    background: #FFFFFF;
    border: 3.5px solid #1A1A1A;
    border-radius: 14px;
    box-shadow: 0 5px 0 #1A1A1A;
    padding: 18px 22px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .lexicon-top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 8px;
    border-bottom: 2px solid #E5E5E5;
    padding-bottom: 6px;
  }
  .lexicon-word {
    font-family: 'Fraunces', serif;
    font-size: 26px;
    font-weight: 900;
  }
  .lexicon-ipa {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    color: #4B5563;
    background: #F3F4F6;
    padding: 2px 8px;
    border-radius: 4px;
    border: 1px solid #D1D5DB;
  }
  .lexicon-def {
    font-size: 15px;
    font-weight: 600;
    color: #1F2937;
    margin-bottom: 6px;
    line-height: 1.4;
  }
  .lexicon-etym {
    font-size: 13px;
    color: #6B7280;
    font-style: italic;
    margin-bottom: 6px;
  }
  .lexicon-sentence {
    font-size: 14px;
    font-weight: 700;
    color: #111827;
    background: #F9FAFB;
    padding: 6px 10px;
    border-radius: 6px;
    border-left: 3.5px solid #1A1A1A;
  }

  /* WWWWWH Bento Box */
  .wwwwwh-bento {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
  }
  .bento-cell {
    background: #FFFFFF;
    border: 3px solid #1A1A1A;
    border-radius: 12px;
    box-shadow: 0 4px 0 #1A1A1A;
    padding: 14px 18px;
  }
  .bento-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    color: #4B5563;
    margin-bottom: 4px;
  }
  .bento-val {
    font-size: 16px;
    font-weight: 700;
    line-height: 1.35;
  }

  .tier-banner {
    border: 3.5px solid #1A1A1A;
    border-radius: 12px;
    box-shadow: 0 5px 0 #1A1A1A;
    padding: 14px 20px;
    margin-bottom: 16px;
    font-weight: 800;
    font-size: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
  .banner-yellow { background: #F9CA24; }
  .banner-green  { background: #6AB04C; color: #FFFFFF; }
  .banner-blue   { background: #4834D4; color: #FFFFFF; }
  .banner-purple { background: #BE2EDD; color: #FFFFFF; }

  footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 2.5px solid #1A1A1A;
    padding-top: 14px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    font-weight: 700;
  }
</style>
</head>
<body>
  <header>
    <div class="brand">
      Connections Assistant
      <span class="brand-badge">DAILY DEEP DIVE</span>
    </div>
    <div class="act-pill">{act_pill}</div>
  </header>

  <main>
    {main_content}
  </main>

  <footer>
    <span>Daily Master Guide • connectionsassistant.com</span>
    <span>{footer_tag}</span>
  </footer>
</body>
</html>
"""


def ordinal_day(n: int) -> str:
    """Format day with English ordinal suffix (1st, 2nd, 3rd, 15th, etc.)."""
    if 11 <= (n % 100) <= 13:
        suffix = "th"
    else:
        suffix = ["th", "st", "nd", "rd", "th"][min(n % 10, 4)]
    return f"{n}{suffix}"


def purge_temp_cache(temp_dir: Path):
    """Purge stale slides, raw audio, and partial video segments from temp directory."""
    if temp_dir.exists():
        count = 0
        for f in temp_dir.glob("*"):
            if f.is_file():
                try:
                    f.unlink()
                    count += 1
                except Exception:
                    pass
        print(f"[✓] Stale temp cache purged: {count} assets removed.")
    else:
        temp_dir.mkdir(parents=True, exist_ok=True)


def build_scenes_for_puzzle(puzzle_data: dict, lexicon_data: dict) -> list[dict]:
    """Dynamically generate all 10 scenes, HTML slide layouts, and speech scripts for any puzzle."""
    from generate_masterclass_thumbnail import TRAPS_BY_DATE

    pdate = puzzle_data.get("date", "2026-11-15")
    pid = str(puzzle_data.get("id", puzzle_data.get("puzzle_number", "1253")))

    try:
        dt = datetime.strptime(pdate, "%Y-%m-%d")
        day_of_week = dt.strftime("%A")
        full_date_str = f"{day_of_week}, {dt.strftime('%B')} {ordinal_day(dt.day)}"
    except Exception:
        day_of_week = "Today"
        full_date_str = pdate

    categories = puzzle_data.get("categories", [])
    if len(categories) < 4:
        raise ValueError("Invalid puzzle data: must contain exactly 4 categories.")

    c_yellow = categories[0]
    c_green = categories[1]
    c_blue = categories[2]
    c_purple = categories[3]

    all_words = [w for c in categories for w in c.get("words", [])]
    starting_board = puzzle_data.get("starting_board", all_words)

    # Trap resolution: check registered traps or build a dynamic 4-tier decoy set
    trap_info = TRAPS_BY_DATE.get(
        pdate,
        {
            "title": 'The Sneaky Cross-Tier Decoy Trap',
            "subtitle": "Watch out for words that tempt an immediate grouping across multiple tiers:",
            "words": [c_yellow["words"][0], c_green["words"][0], c_blue["words"][0], c_purple["words"][0]],
        },
    )
    trap_words_upper = [w.upper() for w in trap_info["words"]]

    # -------------------------------------------------------------
    # SCENE 1: Intro & Starting Grid with Decoy Trap Highlights
    # -------------------------------------------------------------
    grid_tiles_html = []
    for w in starting_board:
        if w.upper() in trap_words_upper:
            grid_tiles_html.append(
                f'<div class="word-tile" style="border: 3.5px dashed #D97706; background: #FEF3C7;">{w} (DECOY)</div>'
            )
        else:
            grid_tiles_html.append(f'<div class="word-tile">{w}</div>')

    scene_01_content = f"""
    <div class="scene-title">Today's Step-by-Step Walkthrough</div>
    <div class="scene-subtitle">Puzzle #{pid} &bull; Spotting {trap_info['title']}</div>
    <div class="grid-4x4">
      {''.join(grid_tiles_html)}
    </div>
    """

    decoy_spoken = ", ".join(trap_info["words"][:-1]) + f", and {trap_info['words'][-1]}"
    scene_01_narration = (
        f"Welcome to Connections Assistant. Today, we walk through the full puzzle for New York Times Connections "
        f"Puzzle {pid} for {full_date_str}. At first glance, the grid presents a sneaky decoy trap: "
        f"{decoy_spoken}. This is a deceptive cross-tier grouping designed to tempt an early guess. "
        f"Today we will break down each category step by step from yellow to purple, followed by the word meanings, "
        f"origins, and pronunciations for all sixteen words."
    )

    # -------------------------------------------------------------
    # Helper for Lexicon Cards & Narration
    # -------------------------------------------------------------
    def render_lexicon_scene(tier_name: str, tier_color: str, cat_words: list[str]) -> tuple[str, str]:
        cards_html = []
        speech_parts = [f"Here are the four words for {tier_name}, along with their meanings, pronunciations, and example sentences:"]

        for w in cat_words:
            entry = lexicon_data.get(w.upper(), {})
            ipa = entry.get("ipa", "")
            pos = entry.get("pos", "word")
            definition = entry.get("definition", f"A key word in today's {tier_name} category.")
            etymology = entry.get("etymology", "Etymology and word origin.")
            sentence = entry.get("sentence", f"The word '{w}' completes today's Connections grouping.")

            ipa_badge = f'<span class="lexicon-ipa">[{ipa}]</span>' if ipa else ""
            cards_html.append(f"""
            <div class="lexicon-card">
              <div class="lexicon-top"><span class="lexicon-word">{w}</span>{ipa_badge}</div>
              <div class="lexicon-def">{definition}</div>
              <div class="lexicon-etym">{etymology}</div>
              <div class="lexicon-sentence">"{sentence}"</div>
            </div>
            """)

            ipa_spoken = f", pronounced {ipa}" if ipa else ""
            speech_parts.append(
                f"{w.title()}{ipa_spoken}. Meaning: {definition} In a sentence: {sentence}."
            )

        content = f"""
        <div class="scene-title" style="font-size: 34px;">{tier_name} Word Meanings & Origins</div>
        <div class="lexicon-card-grid">
          {''.join(cards_html)}
        </div>
        """
        return content, " ".join(speech_parts)

    # -------------------------------------------------------------
    # Helper for WWWWWH Bento
    # -------------------------------------------------------------
    def render_wwwwwh_scene(
        tier_num: int,
        tier_label: str,
        banner_class: str,
        cat: dict,
        who_what: str,
        where_desc: str,
        when_desc: str,
        why_desc: str,
        how_desc: str,
        takeaway: str,
    ) -> tuple[str, str]:
        title = cat.get("title", f"Tier {tier_num}")
        words = cat.get("words", [])
        words_joined = ", ".join(words[:-1]) + f", and {words[-1]}"

        content = f"""
        <div class="tier-banner {banner_class}">
          <span>{tier_label}</span>
          <span>CATEGORY: "{title}"</span>
        </div>
        <div class="wwwwwh-bento">
          <div class="bento-cell"><div class="bento-label">WHO & WHAT</div><div class="bento-val">{who_what}</div></div>
          <div class="bento-cell"><div class="bento-label">WHERE</div><div class="bento-val">{where_desc}</div></div>
          <div class="bento-cell"><div class="bento-label">WHEN TO SOLVE</div><div class="bento-val">{when_desc}</div></div>
          <div class="bento-cell"><div class="bento-label">WHY IT EXISTS</div><div class="bento-val">{why_desc}</div></div>
          <div class="bento-cell"><div class="bento-label">HOW TO VALIDATE</div><div class="bento-val">{how_desc}</div></div>
          <div class="bento-cell"><div class="bento-label">KEY TAKEAWAY</div><div class="bento-val">{takeaway}</div></div>
        </div>
        """

        narration = (
            f"Now we examine Tier {tier_num}. Category title: {title}. "
            f"The Who and What: {who_what} "
            f"Where: Level {tier_num}. "
            f"When to solve: {when_desc} "
            f"Why it exists: {why_desc} "
            f"How to validate: confirm each word fits the category: {words_joined}."
        )
        return content, narration

    # Tier 1 (Yellow)
    s2_content, s2_narration = render_wwwwwh_scene(
        1,
        "🟨 TIER 1 • EASIEST (Direct Synonyms & Clear Links)",
        "banner-yellow",
        c_yellow,
        who_what=f"Words sharing direct, literal synonyms or an unambiguous theme: {c_yellow.get('title', '')}.",
        where_desc="Level 1 Yellow Banner; provides the foundational conceptual anchor of today's grid.",
        when_desc="Solve early to lock in your initial confident group without burning any guesses.",
        why_desc="Anchors the puzzle with direct vocabulary before compound wordplay and lateral mechanics.",
        how_desc=f"Verify that all four words directly satisfy the category theme: {', '.join(c_yellow.get('words', []))}.",
        takeaway="Clear these direct synonyms first to eliminate distraction from trickier lateral tiers.",
    )
    s3_content, s3_narration = render_lexicon_scene("Tier 1", "yellow", c_yellow.get("words", []))

    # Tier 2 (Green)
    s4_content, s4_narration = render_wwwwwh_scene(
        2,
        "🟩 TIER 2 • MODERATE (Contextual Link)",
        "banner-green",
        c_green,
        who_what=f"Items, components, or phrases connected by a common real-world context: {c_green.get('title', '')}.",
        where_desc="Level 2 Green Banner; bridges direct vocabulary with shared thematic settings.",
        when_desc="Solve as your second group once you identify the common situational or practical theme.",
        why_desc="Tests your ability to group terms by functional environment rather than strict dictionary synonymy.",
        how_desc=f"Confirm all four terms belong to the same situational context: {', '.join(c_green.get('words', []))}.",
        takeaway="Focus on the common setting or domain to separate these words from overlapping candidate tiles.",
    )
    s5_content, s5_narration = render_lexicon_scene("Tier 2", "green", c_green.get("words", []))

    # Tier 3 (Blue)
    s6_content, s6_narration = render_wwwwwh_scene(
        3,
        "🟦 TIER 3 • CHALLENGING (Trivia & Patterns)",
        "banner-blue",
        c_blue,
        who_what=f"Terms united by specialized trivia, shared compound words, or structural patterns: {c_blue.get('title', '')}.",
        where_desc="Level 3 Blue Banner; requires specialized domain knowledge or compound pattern recognition.",
        when_desc="Tackle as your penultimate group by testing for shared prefixes, suffixes, or cultural trivia.",
        why_desc="Introduces subtle structural relationships designed to divide remaining candidates.",
        how_desc=f"Verify that each word satisfies the exact compound or trivia formula: {', '.join(c_blue.get('words', []))}.",
        takeaway="Do not fall for surface decoys; ensure the exact structural rule applies across all four tiles.",
    )
    s7_content, s7_narration = render_lexicon_scene("Tier 3", "blue", c_blue.get("words", []))

    # Tier 4 (Purple)
    s8_content, s8_narration = render_wwwwwh_scene(
        4,
        "🟪 TIER 4 • TRICKIEST (Lateral Wordplay)",
        "banner-purple",
        c_purple,
        who_what=f"Clever lateral wordplay, spelling shifts, soundalikes, or hidden words: {c_purple.get('title', '')}.",
        where_desc="Level 4 Purple Banner; the signature cultural trivia and lateral puzzle mechanic of Connections.",
        when_desc="Solved either as an early flash of lateral insight or cleanly as the final four remaining tiles.",
        why_desc="Forces solvers to look at phonetics, letter substitutions, and idioms rather than direct definitions.",
        how_desc=f"Validate the lateral mechanic: {c_purple.get('title', '')}, completed by {', '.join(c_purple.get('words', []))}.",
        takeaway="Purple is the primary streak-breaker; isolating it cleanly protects your winning record.",
    )
    s9_content, s9_narration = render_lexicon_scene("Tier 4", "purple", c_purple.get("words", []))

    # -------------------------------------------------------------
    # SCENE 10: Solved Board Recap & Scratchboard Strategy
    # -------------------------------------------------------------
    scene_10_content = f"""
    <div class="scene-title">Final Board Resolution & Summary</div>
    <div class="scene-subtitle">Puzzle #{pid} Clean 4-Tier Solved State</div>
    <div style="display: flex; flex-direction: column; gap: 12px; margin-bottom: 20px;">
      <div class="tier-banner banner-yellow" style="margin: 0; padding: 10px 16px; font-size: 16px;">
        <span>🟨 "{c_yellow.get('title', '')}": {', '.join(c_yellow.get('words', []))}</span>
      </div>
      <div class="tier-banner banner-green" style="margin: 0; padding: 10px 16px; font-size: 16px;">
        <span>🟩 "{c_green.get('title', '')}": {', '.join(c_green.get('words', []))}</span>
      </div>
      <div class="tier-banner banner-blue" style="margin: 0; padding: 10px 16px; font-size: 16px;">
        <span>🟦 "{c_blue.get('title', '')}": {', '.join(c_blue.get('words', []))}</span>
      </div>
      <div class="tier-banner banner-purple" style="margin: 0; padding: 10px 16px; font-size: 16px;">
        <span>🟪 "{c_purple.get('title', '')}": {', '.join(c_purple.get('words', []))}</span>
      </div>
    </div>
    <div style="background: #FFFFFF; border: 3.5px solid #1A1A1A; border-radius: 14px; box-shadow: 0 5px 0 #1A1A1A; padding: 18px 24px; text-align: center;">
      <h3 style="font-family: 'Fraunces', serif; font-size: 24px; margin-bottom: 6px;">Test Candidate Groups on the Free Scratchboard</h3>
      <p style="font-size: 16px; color: #4B5563; font-weight: 600;">connectionsassistant.com &bull; Zero external API dependencies &bull; 100% Free</p>
    </div>
    """

    scene_10_narration = (
        f"And with that, Puzzle {pid} for {full_date_str} is completely resolved. "
        f"Yellow: {c_yellow.get('title', '')}. Green: {c_green.get('title', '')}. Blue: {c_blue.get('title', '')}. And Purple: {c_purple.get('title', '')}. "
        "To test your candidate groupings every morning without burning your four guesses, visit connectionsassistant.com. "
        "Subscribe for daily video guides, and enjoy your morning puzzle."
    )

    scenes = [
        {
            "id": "scene_01_intro_board",
            "act_pill": f"ACT 1: THE BOARD & {trap_info['title'].upper()}",
            "footer_tag": f"Puzzle #{pid} Analysis",
            "narration": scene_01_narration,
            "content": scene_01_content,
        },
        {
            "id": "scene_02_yellow_wwwwwh",
            "act_pill": "ACT 2: 🟨 TIER 1 • EASIEST (Direct Synonyms)",
            "footer_tag": f'Category: "{c_yellow.get("title", "")}"',
            "narration": s2_narration,
            "content": s2_content,
        },
        {
            "id": "scene_03_yellow_lexicon",
            "act_pill": "ACT 2: 🟨 TIER 1 WORD GUIDE",
            "footer_tag": " • ".join(c_yellow.get("words", [])),
            "narration": s3_narration,
            "content": s3_content,
        },
        {
            "id": "scene_04_green_wwwwwh",
            "act_pill": "ACT 3: 🟩 TIER 2 • MODERATE (Contextual Link)",
            "footer_tag": f'Category: "{c_green.get("title", "")}"',
            "narration": s4_narration,
            "content": s4_content,
        },
        {
            "id": "scene_05_green_lexicon",
            "act_pill": "ACT 3: 🟩 TIER 2 WORD GUIDE",
            "footer_tag": " • ".join(c_green.get("words", [])),
            "narration": s5_narration,
            "content": s5_content,
        },
        {
            "id": "scene_06_blue_wwwwwh",
            "act_pill": "ACT 4: 🟦 TIER 3 • CHALLENGING (Trivia & Patterns)",
            "footer_tag": f'Category: "{c_blue.get("title", "")}"',
            "narration": s6_narration,
            "content": s6_content,
        },
        {
            "id": "scene_07_blue_lexicon",
            "act_pill": "ACT 4: 🟦 TIER 3 WORD GUIDE",
            "footer_tag": " • ".join(c_blue.get("words", [])),
            "narration": s7_narration,
            "content": s7_content,
        },
        {
            "id": "scene_08_purple_wwwwwh",
            "act_pill": "ACT 5: 🟪 TIER 4 • TRICKIEST (Lateral Wordplay)",
            "footer_tag": f'Category: "{c_purple.get("title", "")}"',
            "narration": s8_narration,
            "content": s8_content,
        },
        {
            "id": "scene_09_purple_lexicon",
            "act_pill": "ACT 5: 🟪 TIER 4 WORD GUIDE",
            "footer_tag": " • ".join(c_purple.get("words", [])),
            "narration": s9_narration,
            "content": s9_content,
        },
        {
            "id": "scene_10_solved_and_scratchboard",
            "act_pill": "ACT 6: BOARD SUMMARY & REVIEW",
            "footer_tag": "Zero-Risk Scratchboard • connectionsassistant.com",
            "narration": scene_10_narration,
            "content": scene_10_content,
        },
    ]

    return scenes


def verify_audio_puzzle_parity(puzzle_data: dict, scenes: list[dict]):
    """Strict compile-time parity enforcement: guarantees video audio and slides match today's puzzle."""
    pid = str(puzzle_data.get("id", puzzle_data.get("puzzle_number", "")))
    pdate = str(puzzle_data.get("date", ""))
    all_words = [w.upper() for c in puzzle_data.get("categories", []) for w in c.get("words", [])]

    # 1. Assert Scene 1 has correct puzzle ID
    scene_1 = scenes[0]
    if pid not in scene_1["narration"]:
        raise ValueError(f"[PARITY FAIL] Target Puzzle ID #{pid} is missing from Scene 1 narration!")

    # 2. Assert all 16 words are present in narration and slides
    full_narration = " ".join(s["narration"].upper() for s in scenes)
    full_content = " ".join(s["content"].upper() for s in scenes)

    missing_narration = [w for w in all_words if w not in full_narration]
    missing_content = [w for w in all_words if w not in full_content]

    if missing_narration:
        raise ValueError(f"[PARITY FAIL] Puzzle words missing from narration: {missing_narration}")
    if missing_content:
        raise ValueError(f"[PARITY FAIL] Puzzle words missing from slide content: {missing_content}")

    # 3. Assert NO legacy words from Nov 12 (Puzzle #1250) appear unless they are in today's puzzle
    stale_words = ["DOC BROWN", "MARTY MCFLY", "FLUX CAPACITOR", "GREAT SCOTT"]
    for sw in stale_words:
        if sw not in all_words and (sw in full_narration or sw in full_content):
            raise ValueError(f"[PARITY FAIL] Stale asset '{sw}' from Puzzle #1250 detected in today's scenes!")

    print(f"[✓] Compile-time Parity Guard PASSED for Puzzle #{pid} ({pdate}): all 16 words verified, 0 stale artifacts.")


async def synthesize_speech(text: str, raw_path: Path, eq_path: Path):
    """Synthesize speech using Edge-TTS with pitch/rate and apply FFmpeg low-shelf EQ."""
    communicate = edge_tts.Communicate(text, VOICE_NAME, rate=VOICE_RATE, pitch=VOICE_PITCH)
    await communicate.save(str(raw_path))

    cmd = [
        "ffmpeg", "-y",
        "-i", str(raw_path),
        "-af", EQ_FILTER,
        str(eq_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"[-] FFmpeg EQ error on {raw_path.name}: {res.stderr}")
        eq_path.write_bytes(raw_path.read_bytes())


async def render_slide(page, html_content: str, output_path: Path):
    """Render 1920x1080 slide image using Playwright."""
    await page.set_content(html_content, wait_until="networkidle")
    await page.wait_for_timeout(300)
    await page.screenshot(path=str(output_path), full_page=False)


def get_audio_duration(file_path: Path) -> float:
    """Get audio duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(file_path)
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(res.stdout.strip())
    except Exception:
        return 5.0


def compile_segment(image_path: Path, audio_path: Path, output_path: Path, duration: float):
    """Compile image + audio segment into MP4 using NVENC or libx264."""
    cmd_nvenc = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(image_path),
        "-i", str(audio_path),
        "-c:v", "h264_nvenc", "-preset", "p4", "-b:v", "6M",
        "-c:a", "aac", "-b:a", "192k",
        "-t", f"{duration:.3f}",
        "-pix_fmt", "yuv420p",
        "-shortest",
        str(output_path)
    ]
    res = subprocess.run(cmd_nvenc, capture_output=True, text=True)
    if res.returncode != 0:
        cmd_cpu = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(image_path),
            "-i", str(audio_path),
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k",
            "-t", f"{duration:.3f}",
            "-pix_fmt", "yuv420p",
            "-shortest",
            str(output_path)
        ]
        subprocess.run(cmd_cpu, check=True)


def concatenate_segments(segment_paths: list[Path], final_path: Path):
    """Concatenate all scene MP4 segments into the final video."""
    concat_list = TEMP_DIR / "concat_list.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in segment_paths]
    concat_list.write_text("\n".join(lines), encoding="utf-8")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-c", "copy",
        str(final_path)
    ]
    subprocess.run(cmd, check=True)


def write_video_metadata(
    puzzle_data: dict | Path | str,
    scene_durations: list[float] | None = None,
    output_meta: Path | None = None,
    final_video: Path | None = None,
):
    """Write standardized description and tags metadata for the long-form masterclass."""
    if isinstance(puzzle_data, (str, Path)):
        puzzle_data = json.loads(Path(puzzle_data).read_text(encoding="utf-8"))

    pdate = puzzle_data.get("date", "2026-11-15")
    pid = str(puzzle_data.get("id", puzzle_data.get("puzzle_number", "1253")))
    meta_path = output_meta or METADATA_FILE
    video_path = final_video or FINAL_VIDEO
    thumb_path = meta_path.parent / f"{meta_path.stem.replace('metadata', 'thumbnail')}.png"
    if not thumb_path.exists():
        thumb_path = OUTPUT_DIR / "today_deep_dive_thumbnail.png"

    try:
        dt = datetime.strptime(pdate, "%Y-%m-%d")
        full_date_str = f"{dt.strftime('%A')} {dt.strftime('%b')} {dt.day}, {dt.year}"
        date_short = f"{dt.strftime('%b')} {dt.day}, {dt.year}"
    except Exception:
        full_date_str = pdate
        date_short = pdate

    cats = puzzle_data.get("categories", [])
    y = cats[0] if len(cats) > 0 else {}
    g = cats[1] if len(cats) > 1 else {}
    b = cats[2] if len(cats) > 2 else {}
    p = cats[3] if len(cats) > 3 else {}

    y_title = y.get("title", "TIER 1")
    g_title = g.get("title", "TIER 2")
    b_title = b.get("title", "TIER 3")
    p_title = p.get("title", "TIER 4")

    y_words = ", ".join(y.get("words", []))
    g_words = ", ".join(g.get("words", []))
    b_words = ", ".join(b.get("words", []))
    p_words = ", ".join(p.get("words", []))

    # Calculate timestamps if durations are provided
    timestamps_lines = []
    if scene_durations and len(scene_durations) == 10:
        cum = 0.0
        labels = [
            "Introduction & Decoy Trap Alert",
            f"Act 2: 🟨 TIER 1 • EASIEST ({y_title})",
            f"Tier 1 Words: {y_words}",
            f"Act 3: 🟩 TIER 2 • MODERATE ({g_title})",
            f"Tier 2 Words: {g_words}",
            f"Act 4: 🟦 TIER 3 • CHALLENGING ({b_title})",
            f"Tier 3 Words: {b_words}",
            f"Act 5: 🟪 TIER 4 • TRICKIEST ({p_title})",
            f"Tier 4 Words: {p_words}",
            "Act 6: Solved Board Recap & Scratchboard Strategy",
        ]
        for dur, label in zip(scene_durations, labels):
            m = int(cum // 60)
            s = int(cum % 60)
            timestamps_lines.append(f"{m}:{s:02d} - {label}")
            cum += dur
    else:
        timestamps_lines = [
            "0:00 - Introduction & Decoy Trap Alert",
            f"0:35 - Act 2: 🟨 TIER 1 • EASIEST ({y_title})",
            f"1:10 - Tier 1 Words: {y_words}",
            f"2:13 - Act 3: 🟩 TIER 2 • MODERATE ({g_title})",
            f"2:50 - Tier 2 Words: {g_words}",
            f"3:45 - Act 4: 🟦 TIER 3 • CHALLENGING ({b_title})",
            f"4:22 - Tier 3 Words: {b_words}",
            f"5:16 - Act 5: 🟪 TIER 4 • TRICKIEST ({p_title})",
            f"5:53 - Tier 4 Words: {p_words}",
            "6:39 - Act 6: Solved Board Recap & Scratchboard Strategy",
        ]

    title = f"Todays NYT Connections Explained ({date_short}) | Full Solution & Word Meanings (#{pid})"
    desc = f"""Step-by-step walkthrough and 16-word guide for today's NYT Connections ({full_date_str} • Puzzle #{pid}).

☕ TODAY'S 4-TIER BREAKDOWN:
🟨 TIER 1 • EASIEST (Direct Synonyms): {y_title}
   • Words: {y_words}

🟩 TIER 2 • MODERATE (Contextual Link): {g_title}
   • Words: {g_words}

🟦 TIER 3 • CHALLENGING (Trivia & Patterns): {b_title}
   • Words: {b_words}

🟪 TIER 4 • TRICKIEST (Lateral Wordplay): {p_title}
   • Words: {p_words}

🧩 PRACTICE TODAY'S 16 WORDS RISK-FREE (ZERO SPOILERS):
Copy, paste, or 1-click fill today's 16 words onto our free practice scratchboard without burning your 4 NYT guesses:
https://connectionsassistant.com/

📖 FULL 16-WORD MEANINGS & DAILY ARCHIVE:
https://connectionsassistant.com/breakdowns.html

TIMESTAMPS:
{chr(10).join(timestamps_lines)}

#NYTConnections #ConnectionsHints #WordPuzzle #BrainTeaser #Etymology #Vocabulary #KeepSharp #MorningPuzzle
"""
    tags = (
        "NYT Connections, Connections hints today, Connections solution today, "
        "NYT Connections guide, NYT Connections answers, Rangsk, Connections Rangsk, "
        "Chris Remington, Chris Remington Connections, Connections Companion, "
        "Mashable Connections, WordFinder, Tom's Guide Connections, Forbes Connections, "
        "Wordle Solver, Connections Assistant, word puzzle, vocabulary, word origins, keep sharp, morning brain games"
    )
    comment = "🧩 Practice today's 16 words risk-free (Zero Spoilers) on our Copy/Paste Scratchboard: https://connectionsassistant.com/ | Full word origins & breakdowns: https://connectionsassistant.com/breakdowns.html"

    content = f"""======================================================================
DROP 3: DAILY LONG-FORM MASTERCLASS & WORD GUIDE METADATA
======================================================================
VIDEO FILE:     {video_path}
THUMBNAIL FILE: {thumb_path}

------------------- VIDEO TITLE -------------------
{title}

------------------- DESCRIPTION -------------------
{desc}

----------------- PINNED COMMENT -----------------
{comment}

---------------------- TAGS ----------------------
{tags}
"""
    meta_path.write_text(content, encoding="utf-8")
    print(f"[✓] Metadata staged to {meta_path.name}")


async def generate_deep_dive_masterclass(
    puzzle_file: Path | None = None,
    output_video: Path | None = None,
    output_meta: Path | None = None,
) -> Path:
    """Master generation pipeline for the long-form masterclass with full parity enforcement."""
    p_path = puzzle_file or DEFAULT_PUZZLE_FILE
    out_video = output_video or FINAL_VIDEO
    out_meta = output_meta or METADATA_FILE
    out_video.parent.mkdir(parents=True, exist_ok=True)
    out_meta.parent.mkdir(parents=True, exist_ok=True)

    if not p_path.exists():
        raise FileNotFoundError(f"Puzzle file not found: {p_path}")

    puzzle_data = json.loads(p_path.read_text(encoding="utf-8"))
    pdate = puzzle_data.get("date", "Today")
    pid = puzzle_data.get("id", puzzle_data.get("puzzle_number", "1253"))

    print("======================================================================")
    print("  CONNECTIONS ASSISTANT: DYNAMIC MASTERCLASS GENERATOR (DROP 3)       ")
    print(f"  Target: {pdate} (Puzzle #{pid})                                     ")
    print("  Audio: British Sub-Baritone Calibration (en-GB-RyanNeural -8Hz -2%) ")
    print(f"  Output Video: {out_video.name}                                      ")
    print("======================================================================")

    # 1. Purge stale temp cache completely
    purge_temp_cache(TEMP_DIR)

    # 2. Ingest Lexicon
    from lexical_sync import get_lexicon_data
    all_words = [w for c in puzzle_data.get("categories", []) for w in c.get("words", [])]
    lexicon = get_lexicon_data(BASE_DIR, puzzle_words=all_words)

    # 3. Dynamically build scenes
    scenes = build_scenes_for_puzzle(puzzle_data, lexicon)

    # 4. Strict Parity Guardrail Check
    verify_audio_puzzle_parity(puzzle_data, scenes)

    # 5. Playwright Visual Render & Audio Synthesis Loop
    scene_durations = []
    segment_files = []

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})

        for idx, scene in enumerate(scenes, 1):
            sid = scene["id"]
            print(f"\n[+] Processing Scene {idx}/{len(scenes)}: {sid}...")

            # Render Slide HTML
            html = (
                SLIDE_TEMPLATE
                .replace("{act_pill}", scene["act_pill"])
                .replace("{main_content}", scene["content"])
                .replace("{footer_tag}", scene["footer_tag"])
            )
            slide_img = TEMP_DIR / f"{sid}.png"
            await render_slide(page, html, slide_img)
            print(f"    [✓] Slide rendered: {slide_img.name}")

            # Synthesize Audio
            raw_audio = TEMP_DIR / f"{sid}_raw.mp3"
            eq_audio = TEMP_DIR / f"{sid}_eq.mp3"
            await synthesize_speech(scene["narration"], raw_audio, eq_audio)
            duration = get_audio_duration(eq_audio) + 0.5
            scene_durations.append(duration)
            print(f"    [✓] Audio synthesized with sub-baritone EQ ({duration:.2f}s)")

            # Compile Segment MP4
            segment_mp4 = TEMP_DIR / f"{sid}.mp4"
            compile_segment(slide_img, eq_audio, segment_mp4, duration)
            segment_files.append(segment_mp4)
            print(f"    [✓] Segment compiled: {segment_mp4.name}")

        await browser.close()

    # 6. Concatenate Final MP4
    print(f"\n[+] Concatenating {len(segment_files)} segments into final video -> {out_video.name}...")
    concatenate_segments(segment_files, out_video)
    print(f"[✓] Final Masterclass Video compiled successfully -> {out_video}")

    # 7. Write Video Metadata
    write_video_metadata(puzzle_data, scene_durations, output_meta=out_meta, final_video=out_video)
    print("[✓] Pipeline execution finished cleanly.")
    return out_video


async def main():
    parser = argparse.ArgumentParser(description="Generate Long-Form Masterclass Video")
    parser.add_argument("--puzzle-file", type=str, default=str(DEFAULT_PUZZLE_FILE), help="Path to puzzle JSON")
    parser.add_argument("--output-video", type=str, default=None, help="Output MP4 file path")
    parser.add_argument("--output-meta", type=str, default=None, help="Output metadata file path")
    args = parser.parse_args()

    target_file = Path(args.puzzle_file)
    target_video = Path(args.output_video) if args.output_video else None
    target_meta = Path(args.output_meta) if args.output_meta else None
    await generate_deep_dive_masterclass(target_file, target_video, target_meta)


if __name__ == "__main__":
    asyncio.run(main())
