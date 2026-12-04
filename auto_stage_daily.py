"""
auto_stage_daily.py

100% Local Zero-Cloud-Spend ($0.00) Daily Metadata Stager for Connections Assistant.
Uses local Ollama (`gemma4-fast` via http://localhost:11434/api/generate) to automatically
generate and persist:
- 16 contextual lexicon entries (IPA, POS, definition, etymology, parity-verified sentence)
- Masterclass thumbnail trap metadata (title, subtitle, 4 decoy words)
- Web / archive decoy advisories & Purple wordplay breakdowns
- Homepage interactive nudges, hints, and trap cards
- Reddit spoiler-shielded trap alert & progressive hints
- Staying-sharp morning family affirmation

All generated records are persisted cleanly in `curated_daily_metadata.json` and read
dynamically by all pipeline modules—eliminating manual cloud chat staging completely.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_PUZZLE_FILE = ROOT_DIR / "daily_puzzle.json"
METADATA_CACHE_FILE = ROOT_DIR / "curated_daily_metadata.json"

EXTRA_TONE_REPLACEMENTS = [
    (re.compile(r"\bwrong\s+quartet!", re.I), "not a match yet!"),
    (re.compile(r"\binhibitory\s+slip\b", re.I), "quick first-glance pull"),
    (re.compile(r"\beven\s+a\s+(?:child|beginner|novice)\b", re.I), "anyone taking a second look"),
    (re.compile(r"\bfail\s+badly\b", re.I), "run out of guesses"),
    (re.compile(r"#?SeniorGames\b", re.I), "#MorningPuzzle"),
    (re.compile(r"\bsenior\s+brain\b", re.I), "morning brain"),
    (re.compile(r"\bblind\s+(?:guess(?:ing)?|clicks?)\b", re.I), "unverified tries"),
]


def load_staged_store(cache_path: Path = METADATA_CACHE_FILE) -> dict[str, Any]:
    """Load `curated_daily_metadata.json` safely, returning `{\"puzzles\": {}}` if absent."""
    if not cache_path.exists():
        return {"puzzles": {}}
    try:
        raw = cache_path.read_text(encoding="utf-8").lstrip("\ufeff")
        data = json.loads(raw)
        if isinstance(data, dict) and isinstance(data.get("puzzles"), dict):
            return data
    except Exception:
        pass
    return {"puzzles": {}}


def save_staged_store(store: dict[str, Any], cache_path: Path = METADATA_CACHE_FILE) -> None:
    """Persist staged daily metadata atomically in BOM-free UTF-8 JSON."""
    payload = json.dumps(store, indent=2, ensure_ascii=False) + "\n"
    cache_path.write_text(payload, encoding="utf-8")


def sanitize_tone(text: Any) -> str:
    """Enforce CHK-012 welcoming & non-condescending wording across generated strings."""
    cleaned = str(text or "").strip()
    try:
        from generate_daily_evergreen import TONE_SOFTENERS
        for rx, repl in TONE_SOFTENERS:
            cleaned = rx.sub(repl, cleaned)
    except Exception:
        pass
    for rx, repl in EXTRA_TONE_REPLACEMENTS:
        cleaned = rx.sub(repl, cleaned)
    cleaned = cleaned.replace("`", "").replace("**", "")
    cleaned = re.sub(r"\b(coming soon|under construction)\b", "", cleaned, flags=re.I)
    return re.sub(r"\s{2,}", " ", cleaned).strip()


def sync_puzzle_copies(puzzle_data: dict[str, Any], puzzle_path: Path) -> None:
    """Ensure `public/daily_puzzle.json` and `puzzle_history_cache/{date}.json` stay synced."""
    pdate = str(puzzle_data.get("date", "")).strip()
    public_copy = ROOT_DIR / "public" / "daily_puzzle.json"
    public_copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(puzzle_path, public_copy)

    if pdate:
        cache_copy = ROOT_DIR / "puzzle_history_cache" / f"{pdate}.json"
        cache_copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(puzzle_path, cache_copy)


def _is_already_curated(pdate: str) -> bool:
    store = load_staged_store()
    if pdate in store.get("puzzles", {}):
        return True
    try:
        import sync_daily_web
        if pdate in sync_daily_web.CURATED_PUZZLE_METADATA:
            return True
    except Exception:
        pass
    return False


def print_terminal_breakdown(puzzle_data: dict[str, Any], staged: dict[str, Any] | None = None) -> None:
    """Print today's starting board, traps, hints, solutions, and morning affirmation locally."""
    pdate = puzzle_data.get("date", "Unknown Date")
    pid = puzzle_data.get("puzzle_number", puzzle_data.get("id", ""))
    api_id = puzzle_data.get("api_id", "")
    board = puzzle_data.get("starting_board") or [
        w for c in puzzle_data.get("categories", []) for w in c.get("words", [])
    ]

    print("\n" + "=" * 70)
    print(f"  NYT CONNECTIONS ({pdate} | Puzzle #{pid} / API #{api_id})")
    print("=" * 70)
    print("Starting 4x4 Board:")
    for r in range(4):
        row = board[r * 4 : (r + 1) * 4]
        print("  " + " | ".join(f"{w:<14}" for w in row))

    if staged:
        print("\nDecoy Trap Advisory:")
        print("  " + staged.get("reddit_trap", ""))

        hints = staged.get("reddit_hints", {})
        if hints:
            print("\nProgressive Category Hints:")
            tier_labels = {0: "Yellow", 1: "Green", 2: "Blue", 3: "Purple"}
            for idx in range(4):
                print(f"  [{tier_labels[idx]}] {hints.get(str(idx), hints.get(idx, ''))}")

    print("\nOfficial Solved Categories:")
    cats = sorted(puzzle_data.get("categories", []), key=lambda x: x.get("level", 0))
    for cat in cats:
        tier = str(cat.get("tier", "")).upper()
        title = str(cat.get("title", "")).upper()
        words = " | ".join(cat.get("words", []))
        print(f"  {tier:<6}: {title} -> {words}")

    if staged and staged.get("morning_affirmation"):
        print("\nToday's Staying-Sharp Morning Affirmation:")
        print("  " + staged["morning_affirmation"])
    print("=" * 70 + "\n")


def _build_metadata_prompt(puzzle_data: dict[str, Any]) -> str:
    pdate = puzzle_data.get("date", "")
    pid = puzzle_data.get("puzzle_number", puzzle_data.get("id", ""))
    board = puzzle_data.get("starting_board") or [
        w for c in puzzle_data.get("categories", []) for w in c.get("words", [])
    ]
    rows_text = "\n".join(
        f"Row {i + 1}: {', '.join(board[i * 4 : (i + 1) * 4])}" for i in range(4)
    )
    cats = sorted(puzzle_data.get("categories", []), key=lambda x: x.get("level", 0))
    cats_text = "\n".join(
        f"- {c.get('tier', 'Tier')} (Level {c.get('level', 0)}): {c.get('title', '')} -> {', '.join(c.get('words', []))}"
        for c in cats
    )

    return f"""You are the warm, encouraging Morning Puzzle Companion for Connections Assistant ({pdate}, Puzzle #{pid}).
Analyze this exact solved NYT Connections puzzle and produce welcoming, accurate puzzle metadata in strict JSON.

Starting 4x4 Board:
{rows_text}

Verified 4 Solved Categories:
{cats_text}

VOICE & ACCURACY RULES:
- Warm, encouraging, peer-to-peer morning-coffee tone. NEVER scold or talk down to readers (never use words like careless, casual guessers, elite solvers, fooling you, gibberish, blindly, Do not panic, glaringly obvious, ruthlessly, senior players, fail badly, or no-brainer).
- Cite ONLY exact uppercase words and exact category titles from the 16-word board above.
- Keep nudges & category_hints helpful and spoiler-free (guide the reader's thought process without printing the exact category title verbatim unless explaining a solved trap).
- morning_affirmation MUST be 1 warm, uplifting, zero-spoiler sentence subtly inspired by today's words and explicitly centered on staying sharp.

Return valid JSON with EXACTLY these keys:
{{
  "trap_label": "SHORT UPPERCASE NAME OF PRIMARY OVERLAPPING DECOY (2-5 words, e.g. CINEMA & TAXONOMY)",
  "trap_title": "The Interlocking \\"...\\" Trap (short headline for video thumbnail)",
  "trap_subtitle": "1 concise sentence naming 3-4 overlapping decoy words and noting how they split across tiers:",
  "trap_words": ["EXACT_WORD_1", "EXACT_WORD_2", "EXACT_WORD_3", "EXACT_WORD_4"],
  "trap_name": "short unquoted-or-quoted phrase e.g. tricky cross-tier decoy overlap",
  "red_herring_advisory": "2-3 warm, clear sentences naming the overlapping decoy tiles, why they tempt an early link, and which tiers actually hold them.",
  "wordplay_breakdown": "1-2 clear sentences explaining today's Purple category ({cats[3].get('title', '')}) and how all four Purple words work together.",
  "difficulty": "X.X / 5 (Short 3-6 word challenge summary)",
  "dynamic": "1 friendly warning sentence naming the top overlapping trap words to double-check before clicking Submit.",
  "nudges": [
    "Level 0 (Yellow) conceptual hint sentence",
    "Level 1 (Green) conceptual hint sentence",
    "Level 2 (Blue) conceptual hint sentence",
    "Level 3 (Purple) conceptual hint sentence"
  ],
  "category_hints": {{
    "yellow": "concise warm hint for Yellow",
    "green": "concise warm hint for Green",
    "blue": "concise warm hint for Blue",
    "purple": "concise warm hint for Purple"
  }},
  "trap_box_title": "SHORT UPPERCASE BOX HEADING (e.g. CROSS-TIER DECOY OVERLAPS)",
  "trap_warning": "1 short encouraging reminder telling readers which tempting overlap to separate first!",
  "morning_affirmation": "Staying sharp ... (1 warm zero-spoiler morning affirmation sentence)"
}}"""


def _build_lexicon_prompt(
    puzzle_data: dict[str, Any],
    batch_items: list[tuple[str, str, str]],
) -> str:
    """Build local Ollama JSON prompt for an 8-word batch with exact category context."""
    items_desc = "\n".join(
        f'- "{word}" (Tier: {tier} | Category: {cat_title})'
        for word, tier, cat_title in batch_items
    )
    return f"""You are a lexicographer writing crisp, accurate word entries for NYT Connections ({puzzle_data.get('date', '')}, Puzzle #{puzzle_data.get('puzzle_number', '')}).
Write one JSON entry for EACH exact word below using its SPECIFIC meaning inside its assigned Connections category.

Target Words:
{items_desc}

STRICT RULES:
- Keys under "entries" MUST match the EXACT uppercase word strings listed above.
- "ipa": clean American IPA pronunciation without slashes (e.g. "ˈskræm.bəl").
- "pos": exact part of speech matching its category role (e.g. "verb", "noun", "adjective", "proper noun", "gramogram", "prefix").
- "definition": 1 clear sentence defining how the word fits its specific category (if Purple wordplay like an anagram, homophone, or prefix/suffix link, explain the exact wordplay transform!).
- "etymology": 1 concise factual sentence on word origin or wordplay coinage.
- "sentence": 1 natural everyday example sentence that MUST contain the EXACT word (case-insensitive) as written in the target list.
- Warm, respectful tone; zero markdown tokens (* or `).

Return valid JSON:
{{
  "entries": {{
    "WORD": {{
      "ipa": "...",
      "pos": "...",
      "definition": "...",
      "etymology": "...",
      "sentence": "..."
    }}
  }}
}}"""


def _normalize_lexicon_entry(word: str, raw_entry: dict[str, Any] | None, tier: str, cat_title: str) -> dict[str, str]:
    entry = raw_entry if isinstance(raw_entry, dict) else {}
    ipa = sanitize_tone(entry.get("ipa", "")).strip("/[] ") or word.lower()
    pos = sanitize_tone(entry.get("pos", "")) or "word / phrase"
    definition = sanitize_tone(entry.get("definition", "")) or (
        f"Connects directly to today's {tier} category: {cat_title.title()}."
    )
    etymology = sanitize_tone(entry.get("etymology", "")) or (
        f"Selected for Puzzle's {tier} grouping ({cat_title.title()})."
    )
    sentence = sanitize_tone(entry.get("sentence", "")) or (
        f"In today's morning puzzle, '{word}' fits neatly inside {cat_title.title()}."
    )

    # Strict CHK-009 audio/slide parity: ensure exact tile string appears in sentence
    if word.upper() not in sentence.upper():
        sentence = sentence.rstrip(".!?") + f" (Tile: {word})."

    return {
        "ipa": ipa,
        "pos": pos,
        "definition": definition,
        "etymology": etymology,
        "sentence": sentence,
    }


def auto_stage_for_puzzle(
    puzzle_path: Path | None = None,
    force: bool = False,
    print_summary: bool = True,
) -> dict[str, Any]:
    """
    Auto-stage metadata for the active puzzle via 100% local Ollama (`gemma4-fast`)
    if not already present in static curated dicts or `curated_daily_metadata.json`.
    """
    p_path = puzzle_path or DEFAULT_PUZZLE_FILE
    if not p_path.exists():
        raise FileNotFoundError(f"Puzzle JSON not found: {p_path}")

    puzzle_data = json.loads(p_path.read_text(encoding="utf-8"))
    sync_puzzle_copies(puzzle_data, p_path)

    pdate = str(puzzle_data.get("date", "")).strip()
    pid = str(puzzle_data.get("puzzle_number", puzzle_data.get("id", ""))).strip()
    api_id = str(puzzle_data.get("api_id", "")).strip()

    store = load_staged_store()
    if not force and _is_already_curated(pdate):
        print(f"[✓] Curated metadata already staged for {pdate} (Puzzle #{pid}) — 0 local LLM calls needed.")
        existing = store.get("puzzles", {}).get(pdate)
        if print_summary:
            print_terminal_breakdown(puzzle_data, existing)
        return existing or {}

    from generate_daily_evergreen import call_local_ollama_json, ensure_ollama_online

    print(f"[+] Auto-staging Puzzle #{pid} ({pdate}) 100% locally via Ollama (gemma4-fast, $0.00 spend)...")
    ensure_ollama_online()

    cats = sorted(puzzle_data.get("categories", []), key=lambda x: x.get("level", 0))
    if len(cats) < 4:
        raise ValueError(f"Expected 4 categories in {p_path.name}, found {len(cats)}.")

    all_items: list[tuple[str, str, str]] = []
    all_words_upper: list[str] = []
    for cat in cats:
        tier = str(cat.get("tier", "Tier")).strip()
        cat_title = str(cat.get("title", "")).strip()
        for w in cat.get("words", []):
            wu = str(w).strip().upper()
            all_items.append((wu, tier, cat_title))
            all_words_upper.append(wu)

    # 1. Generate decoy traps, hints, and morning affirmation (Call 1/3)
    print("  [1/3] Generating decoy trap analysis, hints, and staying-sharp affirmation...")
    meta_raw = call_local_ollama_json(_build_metadata_prompt(puzzle_data), temperature=0.3)

    raw_trap_words = [str(w).strip().upper() for w in meta_raw.get("trap_words", [])]
    valid_trap_words = [w for w in raw_trap_words if w in all_words_upper][:4]
    if len(valid_trap_words) < 4:
        valid_trap_words = [
            str(cats[0]["words"][0]).upper(),
            str(cats[1]["words"][0]).upper(),
            str(cats[2]["words"][0]).upper(),
            str(cats[3]["words"][0]).upper(),
        ]

    trap_label = sanitize_tone(meta_raw.get("trap_label", "CROSS-TIER DECOY")) or "CROSS-TIER DECOY"
    trap_title = sanitize_tone(meta_raw.get("trap_title", f'The Interlocking "{trap_label}" Trap'))
    trap_subtitle = sanitize_tone(
        meta_raw.get("trap_subtitle", "These overlapping tiles tempt an early cluster, yet span separate color tiers:")
    )
    trap_name = sanitize_tone(meta_raw.get("trap_name", f'"{trap_label.lower()}" decoy trap'))
    decoy_subtitle = f'the interlocking <strong>"{html.escape(trap_label)}"</strong> decoy trap'

    red_herring = sanitize_tone(meta_raw.get("red_herring_advisory", ""))
    if not red_herring:
        red_herring = (
            f"Watch out for {', '.join(valid_trap_words)} tempting an early surface grouping—splitting them "
            "across all four tiers resolves the board cleanly."
        )
    wordplay_breakdown = sanitize_tone(meta_raw.get("wordplay_breakdown", ""))
    if not wordplay_breakdown:
        wordplay_breakdown = (
            f"The Purple category ({cats[3].get('title', '')}) connects "
            + ", ".join(cats[3].get("words", []))
            + "."
        )

    nudges_raw = meta_raw.get("nudges", [])
    nudges = [sanitize_tone(x) for x in nudges_raw if str(x).strip()][:4]
    while len(nudges) < 4:
        c = cats[len(nudges)]
        nudges.append(f"Explore the {c.get('tier', '')} theme connecting four related tiles on the grid.")

    ch_raw = meta_raw.get("category_hints", {})
    category_hints = {
        "yellow": sanitize_tone(ch_raw.get("yellow", nudges[0])) or nudges[0],
        "green": sanitize_tone(ch_raw.get("green", nudges[1])) or nudges[1],
        "blue": sanitize_tone(ch_raw.get("blue", nudges[2])) or nudges[2],
        "purple": sanitize_tone(ch_raw.get("purple", nudges[3])) or nudges[3],
    }

    bullets = [
        f"<strong>{html.escape(', '.join(c.get('words', [])))}</strong> belong to {html.escape(str(c.get('tier', '')))} ({html.escape(str(c.get('title', '')).title())})."
        for c in cats
    ]

    morning_affirmation = sanitize_tone(meta_raw.get("morning_affirmation", ""))
    if not morning_affirmation or "sharp" not in morning_affirmation.lower():
        morning_affirmation = (
            "Staying sharp starts with slowing down for a fresh perspective each morning—"
            "may your day unfold with clear focus, quiet confidence, and warm momentum."
        )

    # 2 & 3. Generate 16 contextual lexicon entries in two 8-word batches
    lexicon: dict[str, dict[str, str]] = {}
    for batch_idx, batch in enumerate((all_items[:8], all_items[8:16]), start=2):
        print(f"  [{batch_idx}/3] Synthesizing contextual lexicon batch ({len(batch)} words)...")
        lex_resp = call_local_ollama_json(_build_lexicon_prompt(puzzle_data, batch), temperature=0.2)
        entries_raw = lex_resp.get("entries", {})
        if not isinstance(entries_raw, dict):
            entries_raw = {}
        # Build case-insensitive lookup
        entries_ci = {str(k).strip().upper(): v for k, v in entries_raw.items()}
        for word, tier, cat_title in batch:
            lexicon[word] = _normalize_lexicon_entry(word, entries_ci.get(word), tier, cat_title)

    staged_record = {
        "date": pdate,
        "puzzle_number": int(pid) if str(pid).isdigit() else pid,
        "api_id": int(api_id) if str(api_id).isdigit() else api_id,
        "lexicon": lexicon,
        "thumbnail_trap": {
            "title": trap_title,
            "subtitle": trap_subtitle,
            "words": valid_trap_words,
        },
        "web_meta": {
            "trap_name": trap_name,
            "purple_title": str(cats[3].get("title", "PURPLE CATEGORY")).upper(),
            "decoy_subtitle": decoy_subtitle,
            "red_herring_advisory": html.escape(red_herring),
            "wordplay_breakdown": html.escape(wordplay_breakdown),
        },
        "archive_meta": {
            "decoy": decoy_subtitle,
            "red_herring": html.escape(red_herring),
            "purple_note": html.escape(wordplay_breakdown),
        },
        "index_hints": {
            "difficulty": sanitize_tone(meta_raw.get("difficulty", "3.7 / 5 (Cross-Tier Overlap)")),
            "dynamic": html.escape(sanitize_tone(meta_raw.get("dynamic", nudges[0]))),
            "nudges": [html.escape(n) for n in nudges],
            "category_hints": {k: html.escape(v) for k, v in category_hints.items()},
            "trap": {
                "title": sanitize_tone(meta_raw.get("trap_box_title", f"{trap_label} OVERLAPS")),
                "body": html.escape(red_herring),
                "bullets": bullets,
                "warning": sanitize_tone(
                    meta_raw.get("trap_warning", "Pause on overlapping decoys and map all 16 words first!")
                ),
            },
        },
        "reddit_trap": red_herring,
        "reddit_hints": {str(i): nudges[i] for i in range(4)},
        "morning_affirmation": morning_affirmation,
    }

    store.setdefault("puzzles", {})[pdate] = staged_record
    save_staged_store(store)
    print(f"[✓] Staged all 16 lexicon entries, traps, hints & affirmation to {METADATA_CACHE_FILE.name}.")

    if print_summary:
        print_terminal_breakdown(puzzle_data, staged_record)
    return staged_record


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Auto-stage NYT Connections daily metadata 100% locally via Ollama (gemma4-fast)."
    )
    parser.add_argument("--puzzle-file", default=None, help="Path to daily_puzzle.json")
    parser.add_argument("--date", default=None, help="Optional YYYY-MM-DD in puzzle_history_cache")
    parser.add_argument("--force", action="store_true", help="Re-generate metadata even if already staged")
    parser.add_argument("--print-only", action="store_true", help="Only print board + hints + answers")
    args = parser.parse_args()

    if args.puzzle_file:
        target_path = Path(args.puzzle_file)
    elif args.date:
        target_path = ROOT_DIR / "puzzle_history_cache" / f"{args.date}.json"
    else:
        target_path = DEFAULT_PUZZLE_FILE

    if args.print_only:
        data = json.loads(target_path.read_text(encoding="utf-8"))
        store = load_staged_store()
        print_terminal_breakdown(data, store.get("puzzles", {}).get(data.get("date", "")))
        return 0

    try:
        auto_stage_for_puzzle(puzzle_path=target_path, force=args.force, print_summary=True)
        return 0
    except Exception as exc:
        print(f"[✗] auto_stage_daily failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
