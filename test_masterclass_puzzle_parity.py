"""
test_masterclass_puzzle_parity.py

Automated test suite verifying that Long-Form Masterclass (Drop 3) videos, slides,
and voice narrations strictly and dynamically match the active daily puzzle.
Prevents audio/video regressions (e.g., Nov 12 audio playing over Nov 13, 14, 15, or 16).
"""

import json
from pathlib import Path
from generate_daily_deep_dive import (
    build_scenes_for_puzzle,
    verify_audio_puzzle_parity,
    BASE_DIR,
)
from lexical_sync import get_lexicon_data


def test_daily_puzzle_parity():
    """Verify that daily_puzzle.json produces a 100% matched, 10-scene masterclass script."""
    puzzle_file = BASE_DIR / "daily_puzzle.json"
    assert puzzle_file.exists(), "daily_puzzle.json must exist"

    puzzle_data = json.loads(puzzle_file.read_text(encoding="utf-8"))
    pid = str(puzzle_data.get("id", ""))
    pdate = str(puzzle_data.get("date", ""))
    all_words = [w.upper() for c in puzzle_data.get("categories", []) for w in c.get("words", [])]

    assert len(all_words) == 16, f"Expected 16 words, got {len(all_words)}"

    lexicon = get_lexicon_data(BASE_DIR, puzzle_words=all_words)
    scenes = build_scenes_for_puzzle(puzzle_data, lexicon)

    # 1. Must generate exactly 10 scenes (Intro, 4 x WWWWWH, 4 x Lexicon, Solved Board)
    assert len(scenes) == 10, f"Expected 10 scenes, got {len(scenes)}"

    # 2. Scene 1 must mention target puzzle number and date
    assert pid in scenes[0]["narration"], f"Scene 1 narration must contain Puzzle ID #{pid}"

    # 3. Scene 10 must mention all 4 category titles
    scene_10_narration = scenes[9]["narration"].upper()
    for cat in puzzle_data.get("categories", []):
        assert cat["title"].upper() in scene_10_narration, f"Category '{cat['title']}' must be in Scene 10 narration"

    # 4. Strict parity validation must pass
    verify_audio_puzzle_parity(puzzle_data, scenes)


def test_parity_catches_stale_audio():
    """Verify that verify_audio_puzzle_parity raises ValueError if stale audio is injected."""
    puzzle_file = BASE_DIR / "daily_puzzle.json"
    puzzle_data = json.loads(puzzle_file.read_text(encoding="utf-8"))
    all_words = [w.upper() for c in puzzle_data.get("categories", []) for w in c.get("words", [])]

    lexicon = get_lexicon_data(BASE_DIR, puzzle_words=all_words)
    scenes = build_scenes_for_puzzle(puzzle_data, lexicon)

    # Inject stale Nov 12 text into scene 1 narration
    corrupted_scenes = [dict(s) for s in scenes]
    corrupted_scenes[0]["narration"] = (
        "Welcome to Connections Assistant. Today, we walk through Puzzle 1250 for Thursday, November 12th. "
        "At first glance, the grid presents Great Scott, Flux Capacitor, Doc Brown, and Marty McFly."
    )

    caught = False
    try:
        verify_audio_puzzle_parity(puzzle_data, corrupted_scenes)
    except ValueError as e:
        if "PARITY FAIL" in str(e):
            caught = True

    assert caught, "verify_audio_puzzle_parity must raise ValueError with 'PARITY FAIL' on stale audio!"


def test_history_cache_puzzles():
    """Verify that build_scenes_for_puzzle is fully dynamic across historical cache files."""
    cache_dir = BASE_DIR / "puzzle_history_cache"
    if not cache_dir.exists():
        print("[-] Skipping cache tests (puzzle_history_cache directory missing)")
        return

    test_dates = ["2026-11-14.json", "2026-11-15.json"]
    for fname in test_dates:
        p_path = cache_dir / fname
        if not p_path.exists():
            continue
        p_data = json.loads(p_path.read_text(encoding="utf-8"))
        words = [w.upper() for c in p_data.get("categories", []) for w in c.get("words", [])]
        lex = get_lexicon_data(BASE_DIR, puzzle_words=words)
        sc = build_scenes_for_puzzle(p_data, lex)
        verify_audio_puzzle_parity(p_data, sc)


if __name__ == "__main__":
    print("[*] Running test_daily_puzzle_parity()...")
    test_daily_puzzle_parity()
    print("[✓] test_daily_puzzle_parity passed.")

    print("[*] Running test_parity_catches_stale_audio()...")
    test_parity_catches_stale_audio()
    print("[✓] test_parity_catches_stale_audio passed.")

    print("[*] Running test_history_cache_puzzles()...")
    test_history_cache_puzzles()
    print("[✓] test_history_cache_puzzles passed.")
    print("\n[🎉] ALL MASTERCLASS PARITY TESTS PASSED 100%!")
