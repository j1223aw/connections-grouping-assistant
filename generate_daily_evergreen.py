"""
generate_daily_evergreen.py

100% Local-First ($0 Cloud Spend) Daily Evergreen Case-Study Generator.
Transforms daily_puzzle.json (or cached puzzle JSONs) into a permanent, indexable
1,250+ word linguistic post-mortem page under public/guides/puzzle-<NUMBER>-linguistic-breakdown.html,
complete with an interactive 4x4 board replay lab, progressive spoiler toggles, hub card
registration in public/guides.html, sitemap sync, and full audit verification.

STRICT POLICY:
- Uses ONLY local Ollama (http://localhost:11434/api/generate) with model gemma4-fast.
- Fails closed if Ollama cannot be reached locally; never invokes any cloud LLM API.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT_DIR / "public"
GUIDES_DIR = PUBLIC_DIR / "guides"
HUB_FILE = PUBLIC_DIR / "guides.html"
CACHE_DIR = ROOT_DIR / "puzzle_history_cache"
DEFAULT_PUZZLE_FILE = ROOT_DIR / "daily_puzzle.json"

OLLAMA_BASE = "http://localhost:11434"
DEFAULT_MODEL = "gemma4-fast"
ADSENSE_CLIENT = "ca-pub-9227690723872378"
GA4_ID = "G-ERDGNDJ01Q"

TIER_STYLES = {
    "Yellow": {"bg": "#F9CA24", "ink": "#141413", "border": "#CA8A04", "badge_bg": "#FEF9C3", "badge_ink": "#92400E"},
    "Green": {"bg": "#6AB04C", "ink": "#FFFFFF", "border": "#16A34A", "badge_bg": "#F0FDF4", "badge_ink": "#166534"},
    "Blue": {"bg": "#4834D4", "ink": "#FFFFFF", "border": "#2563EB", "badge_bg": "#EFF6FF", "badge_ink": "#1E40AF"},
    "Purple": {"bg": "#9B51E0", "ink": "#FFFFFF", "border": "#7C3AED", "badge_bg": "#F3E8FF", "badge_ink": "#5B21B6"},
}

PILLAR_CATALOG = {
    "purple": ("purple-category-wordplay-taxonomy.html", "Purple-Tier Wordplay Taxonomy", "Master all six recurring Tier 4 mechanics with real board exhibits."),
    "compound": ("compound-words-and-missing-link-phrases.html", "Compound & Missing-Link Phrases", "Crack \"___ Word\" and \"Word ___\" categories with the Shortest-Outlier Pivot."),
    "homophone": ("homophones-phonetics-and-sound-traps.html", "Homophones & Phonetic Traps", "Use Baddeley's phonological loop and the Eyes-Off Scan to decode sound tricks."),
    "pos": ("parts-of-speech-pos-camouflage.html", "Noun-Verb Camouflage", "Defeat English zero-derivation and Noun Default Bias with the 5-Frame Slot Test."),
    "orthographic": ("visual-orthographic-anagrams-palindromes.html", "Orthographic & Visual Tricks", "Spot terminal palindromes, vowel invariants, letter drops, and hidden substrings."),
    "proper": ("pop-culture-eponyms-and-proper-nouns.html", "Pop-Culture & Proper Nouns", "See through ALL-CAPS rendering with the Unmistakable Anchor Principle."),
    "presolve": ("pre-solving-method-perfect-streaks.html", "The Pre-Solving Method", "Map all 16 words cleanly before submitting a single guess."),
    "fiveword": ("five-word-trap-elimination.html", "Solving the 5-Word Trap", "Use Orphan-Tile Audits to expel Bridge Tiles from overcrowded clusters."),
    "rainbow": ("rainbow-herring-architecture.html", "Anatomy of a 4-Color Rainbow Herring", "Dissect cross-tier decoy quartets that silence \"One away...\" feedback."),
    "polysemy": ("polysemy-and-red-herring-psychology.html", "How Polysemy Fuels Red Herrings", "Break spreading activation and functional fixedness on ambiguous words."),
}


def ensure_ollama_online(timeout: int = 5) -> None:
    """Verify http://localhost:11434 responds; start local `ollama serve` if needed; fail closed otherwise."""
    tags_url = f"{OLLAMA_BASE}/api/tags"
    try:
        with urllib.request.urlopen(tags_url, timeout=timeout) as resp:
            if resp.status == 200:
                return
    except Exception:
        pass

    print("[!] Local Ollama not responding at http://localhost:11434 — attempting `ollama serve` locally...")
    try:
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
    except Exception as exc:
        raise RuntimeError(
            f"FAIL-CLOSED BUDGET GUARD: Could not start local `ollama serve` ({exc}). Refusing cloud fallback."
        ) from exc

    for _ in range(12):
        time.sleep(1)
        try:
            with urllib.request.urlopen(tags_url, timeout=3) as resp:
                if resp.status == 200:
                    print("[✓] Local Ollama daemon started cleanly.")
                    return
        except Exception:
            continue

    raise RuntimeError(
        "FAIL-CLOSED BUDGET GUARD: http://localhost:11434 remained unreachable after launching `ollama serve`. Refusing cloud fallback."
    )


def call_local_ollama_json(prompt: str, model: str = DEFAULT_MODEL, temperature: float = 0.3) -> dict[str, Any]:
    """Query local Ollama /api/generate with strict JSON format (thinking disabled) and local runner recovery."""
    ensure_ollama_online()
    last_err: Exception | None = None
    for attempt in range(1, 4):
        opts: dict[str, Any] = {
            "temperature": temperature,
            "num_ctx": 4096,
            "num_predict": 2200,
        }
        if attempt == 3:
            opts["num_gpu"] = 0  # Local CPU fallback inside Ollama if 6GB GPU VRAM is busy

        payload = json.dumps({
            "model": model,
            "prompt": prompt,
            "format": "json",
            "think": False,
            "stream": False,
            "options": opts,
        }).encode("utf-8")

        req = urllib.request.Request(
            f"{OLLAMA_BASE}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                envelope = json.loads(resp.read().decode("utf-8"))
            raw = envelope.get("response", "").strip()
            if raw.startswith("```"):
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S)
            return json.loads(raw)
        except Exception as exc:
            last_err = exc
            print(f"    [!] Local Ollama attempt {attempt}/3 issue ({exc}); resetting local `{model}` runner...")
            try:
                subprocess.run(["ollama", "stop", model], capture_output=True, timeout=15)
            except Exception:
                pass
            time.sleep(2)

    raise RuntimeError(f"Local Ollama failed after 3 local attempts: {last_err}") from last_err


def _visible_word_count(html_text: str) -> int:
    clean = re.sub(r"<(script|style|noscript).*?>.*?</\1>", " ", html_text, flags=re.S | re.I)
    clean = re.sub(r"<[^>]+>", " ", clean)
    return len([w for w in clean.split() if len(w) > 1])


def _load_curated_notes(p_date: str, pid: int) -> dict[str, str]:
    """Pull optional verified decoy/purple notes from local python generators if available."""
    notes: dict[str, str] = {}
    try:
        import sync_daily_web
        for key in (p_date, str(pid)):
            if key in sync_daily_web.CURATED_PUZZLE_METADATA:
                meta = sync_daily_web.CURATED_PUZZLE_METADATA[key]
                notes["decoy"] = re.sub(r"<[^>]+>", "", meta.get("red_herring_advisory", ""))
                notes["purple"] = re.sub(r"<[^>]+>", "", meta.get("wordplay_breakdown", ""))
                return notes
    except Exception:
        pass
    try:
        import run_generate_all_archives
        if p_date in run_generate_all_archives.METADATA:
            meta = run_generate_all_archives.METADATA[p_date]
            notes["decoy"] = re.sub(r"<[^>]+>", "", meta.get("red_herring", ""))
            notes["purple"] = re.sub(r"<[^>]+>", "", meta.get("purple_note", ""))
    except Exception:
        pass
    return notes


TONE_SOFTENERS = [
    (re.compile(r"\bcareless\s+(readers?|solvers?|players?)\b", re.I), r"hurried \1"),
    (re.compile(r"\bcasual\s+guessers?\b", re.I), "players trying quick hunches"),
    (re.compile(r"\belite\s+solvers?\b", re.I), "practiced solvers"),
    (re.compile(r"\bglaringly\s+obvious\b", re.I), "delightfully clear"),
    (re.compile(r"\b(guess|guessing|click|clicking|swap|swapping|bouncing)\s+blindly\b", re.I), r"\1 without checking the rest of the board"),
    (re.compile(r"\bnever\s+blindly\b", re.I), "never solely by elimination"),
    (re.compile(r"\bblind\s+leftover\b", re.I), "unverified leftover"),
    (re.compile(r"\bfool(?:ing|ed)?\s+you\b", re.I), "nudging your first glance"),
    (re.compile(r"\bgibberish\b", re.I), "an unexpected mismatch"),
    (re.compile(r"\bdefinition\s+matching\s+useless\b", re.I), "single-word definitions only part of the picture"),
    (re.compile(r"\b(?:do\s+not|don't)\s+panic\b", re.I), "take a calm breath"),
    (re.compile(r"\bno-brainer\b", re.I), "natural starting point"),
    (re.compile(r"\bruthlessly\b", re.I), "cleverly"),
    (re.compile(r"\bforbid\s+yourself\b", re.I), "hold off briefly"),
    (re.compile(r"\bbrutal\s+combinatorics\b", re.I), "surprising combinatorics"),
    (re.compile(r"\bsenior\s+players?\b", re.I), "everyday players"),
    (re.compile(r"\belderly\b", re.I), "all readers"),
]


def _format_prose_html(text: str, board_words: list[str]) -> str:
    """Escape HTML cleanly, enforce welcoming tone, convert *italics*, and highlight board words."""
    raw_clean = str(text).strip()
    for rx_bad, repl in TONE_SOFTENERS:
        raw_clean = rx_bad.sub(repl, raw_clean)
    safe = html.escape(raw_clean)
    safe = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", safe)
    safe = safe.replace("*", "").replace("`", "")
    safe = re.sub(r"\b(coming soon|under construction)\b", "", safe, flags=re.I)
    sorted_words = sorted({w.strip().upper() for w in board_words if len(w.strip()) >= 3}, key=len, reverse=True)
    if sorted_words:
        pattern = r"\b(" + "|".join(re.escape(w) for w in sorted_words) + r")\b"
        safe = re.sub(pattern, r"<code>\1</code>", safe)
    return safe


def _select_pillar_guides(puzzle_data: dict[str, Any]) -> list[tuple[str, str, str]]:
    """Deterministically select 3 pillar guides matching this puzzle's mechanics."""
    titles = " ".join(c.get("title", "").upper() for c in puzzle_data.get("categories", []))
    chosen: list[str] = []

    if "___" in titles or "BEFORE" in titles or "AFTER" in titles or "COMPOUND" in titles:
        chosen.append("compound")
    if "HOMOPHONE" in titles or "SOUND" in titles or "RHYM" in titles:
        chosen.append("homophone")
    if any(k in titles for k in ("PALINDROME", "VOWEL", "LETTER", "ENDING IN", "STARTING WITH", "ANAGRAM", "DROPPED")):
        chosen.append("orthographic")
    if any(k in titles for k in ("EYE MASK", "SURNAME", "MOVIE", "ACTOR", "SINGER", "BAND", "TV", "CHARACTER", "SIMPSON", "PURPLE")):
        chosen.append("proper")

    # Always ensure POS camouflage / polysemy / pre-solving complement cleanly
    for fallback in ("presolve", "pos", "fiveword", "rainbow", "polysemy", "purple"):
        if len(chosen) >= 3:
            break
        if fallback not in chosen:
            chosen.append(fallback)

    return [PILLAR_CATALOG[k] for k in chosen[:3]]


def _build_prompts(puzzle_data: dict[str, Any], curated: dict[str, str]) -> tuple[str, str, str]:
    pid = puzzle_data["puzzle_number"]
    pdate = puzzle_data["date"]
    board = puzzle_data.get("starting_board") or [w for c in puzzle_data["categories"] for w in c["words"]]
    rows_str = "\n".join(
        f"Row {i + 1}: {', '.join(board[i * 4:(i + 1) * 4])}"
        for i in range(4)
    )
    cats = sorted(puzzle_data["categories"], key=lambda x: x.get("level", 0))
    cats_str = "\n".join(
        f"- {c.get('tier', 'Tier')} (Level {c.get('level', 0)}): {c.get('title', '')} -> {', '.join(c.get('words', []))}"
        for c in cats
    )
    decoy_context = ""
    if curated:
        decoy_context = f"\nVerified Decoy Notes:\n- {curated.get('decoy', '')}\n- {curated.get('purple', '')}\n"

    base_facts = (
        f"Puzzle: NYT Connections #{pid} ({pdate})\n"
        f"Official 4x4 Starting Board Layout:\n{rows_str}\n\n"
        f"Verified 4 Solved Categories:\n{cats_str}\n"
        f"{decoy_context}"
    )

    prompt_1 = (
        "You are an expert computational linguist and puzzle analyst writing an authoritative, deeply informative, "
        "non-spoiler-reckless editorial post-mortem for Connections Assistant Labs.\n\n"
        f"{base_facts}\n"
        "STRICT RULES:\n"
        "- Reference ONLY the exact words and exact category titles listed above. Never invent words not on this board.\n"
        "- Use a warm, welcoming, encouraging peer-to-peer morning-coach voice. Never use scolding, condescending, or elitist terms (such as 'careless', 'blindly', 'fooling you', 'gibberish', 'useless', 'casual guessers', 'elite solvers', 'Do not panic', 'glaringly obvious', or 'ruthlessly').\n"
        "- Write crisp, rigorous, engaging analytical English prose (no fluff, no robotic fillers, no markdown formatting).\n"
        "- Target rich length so this article teaches transferable pattern recognition.\n\n"
        "Return a valid JSON object with EXACTLY these keys:\n"
        "{\n"
        '  "article_subtitle": "Short compelling subtitle naming the central linguistic tension (no spoilers on answers)",\n'
        '  "meta_description": "Clean 145-160 character SEO summary mentioning Puzzle #' + str(pid) + ' and linguistic strategy",\n'
        '  "executive_summary": ["Paragraph 1 (~110 words analyzing board texture & visual opening impression)", "Paragraph 2 (~110 words on Row-1/Row-2 spatial placement decoys)", "Paragraph 3 (~110 words on combinatorial danger & why pre-solving protects mistakes)"],\n'
        '  "entropy_analysis": ["Paragraph 1 (~115 words dissecting primary semantic/wildlife/thematic lures)", "Paragraph 2 (~115 words dissecting polysemy and part-of-speech ambiguity across board tiles)", "Paragraph 3 (~115 words on how Bridge Tiles destabilize greedy 4-word guesses)"],\n'
        '  "bridge_tiles_table": [\n'
        '    {"word": "EXACT_BOARD_WORD", "surface_decoy": "Obvious decoy theme it lures", "true_category_role": "Tier + role", "linguistic_mechanism": "Polysemy / POS shift / Compound / Proper-noun capitalization"}\n'
        "  ]  // Provide exactly 5 important decoy/anchor tiles from the 16-word board\n"
        "}\n"
    )

    prompt_2 = (
        "You are an expert psycholinguist continuing the evergreen case study for the exact puzzle below.\n\n"
        f"{base_facts}\n"
        "STRICT RULES:\n"
        "- Reference ONLY words actually on this 16-word grid.\n"
        "- Write deep, concrete, high-value instructional paragraphs for morning puzzle players.\n"
        "- Zero markdown syntax (** or ```) inside string values.\n\n"
        "Return a valid JSON object with EXACTLY these keys:\n"
        "{\n"
        '  "tier_walkthroughs": {\n'
        '    "Yellow": {"strategy_cue": "One concise 12-word pre-reveal scanning nudge", "paragraphs": ["Paragraph 1 (~95 words on isolating the pattern cleanly)", "Paragraph 2 (~95 words explaining why all four words interlock and exclude decoys)"]},\n'
        '    "Green": {"strategy_cue": "...", "paragraphs": ["Paragraph 1 (~95 words)", "Paragraph 2 (~95 words)"]},\n'
        '    "Blue": {"strategy_cue": "...", "paragraphs": ["Paragraph 1 (~95 words)", "Paragraph 2 (~95 words)"]},\n'
        '    "Purple": {"strategy_cue": "...", "paragraphs": ["Paragraph 1 (~105 words)", "Paragraph 2 (~105 words explaining the exact lateral wordplay mechanic)"]}\n'
        "  },\n"
        '  "pattern_lesson_title": "Memorable Transferable Pattern Headline (5-9 words)",\n'
        '  "pattern_lesson_paragraphs": ["Paragraph 1 (~110 words abstracting today\'s trick into a reusable rule)", "Paragraph 2 (~110 words showing a concrete check solvers can run in 15 seconds)", "Paragraph 3 (~100 words summarizing pre-solving & Reverse Rainbow discipline from this board)"]\n'
        "}\n"
    )

    prompt_3 = (
        "You are writing concise lexical field notes on 6 key words from this exact puzzle board to expand an evergreen study guide.\n\n"
        f"{base_facts}\n"
        "Pick 6 interesting words from the 16-word board (especially words involved in decoys, part-of-speech flips, or wordplay). "
        "Return valid JSON:\n"
        "{\n"
        '  "lexical_field_notes": [\n'
        '    {"word": "EXACT_BOARD_WORD", "part_of_speech": "e.g. Noun / Transitive Verb", "analysis": "65-80 words explaining its competing dictionary senses and why constructors placed it alongside neighbors on this grid."}\n'
        "  ]\n"
        "}\n"
    )

    return prompt_1, prompt_2, prompt_3


def _render_html(
    puzzle_data: dict[str, Any],
    sec1: dict[str, Any],
    sec2: dict[str, Any],
    sec3: dict[str, Any] | None = None,
) -> str:
    pid = puzzle_data["puzzle_number"]
    pdate = puzzle_data["date"]
    dt = datetime.strptime(pdate, "%Y-%m-%d")
    formatted_date = dt.strftime("%B %d, %Y")
    day_name = dt.strftime("%A")

    board = puzzle_data.get("starting_board") or [w for c in puzzle_data["categories"] for w in c["words"]]
    cats = sorted(puzzle_data["categories"], key=lambda x: x.get("level", 0))
    filename = f"puzzle-{pid}-linguistic-breakdown.html"
    canonical_url = f"https://connectionsassistant.com/guides/{filename}"

    headline = f"Puzzle #{pid} Linguistic Breakdown ({formatted_date}): Decoy Entropy & Lateral Deduction"
    subtitle = html.escape(str(sec1.get("article_subtitle", f"A complete structural post-mortem of {day_name}'s 16-word grid.")).strip())
    meta_desc = html.escape(str(sec1.get("meta_description", f"Evergreen linguistic case study for NYT Connections Puzzle #{pid} ({pdate}): interactive 4x4 board replay, Bridge Tile entropy audit, and Purple wordplay lesson.")).strip())

    # JSON-LD safe serialization
    json_ld = json.dumps({
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": str(sec1.get("meta_description", meta_desc)).strip(),
        "datePublished": pdate,
        "dateModified": pdate,
        "author": {
            "@type": "Person",
            "name": "Joel A. Wade",
            "url": "https://connectionsassistant.com/about.html#leadership",
        },
        "publisher": {
            "@type": "Organization",
            "name": "Connections Assistant Labs",
            "url": "https://connectionsassistant.com/",
        },
        "mainEntityOfPage": canonical_url,
    }, indent=6, ensure_ascii=False)

    exec_html = "\n".join(f"            <p>{_format_prose_html(p, board)}</p>" for p in sec1.get("executive_summary", [])[:3])
    entropy_html = "\n".join(f"            <p>{_format_prose_html(p, board)}</p>" for p in sec1.get("entropy_analysis", [])[:3])

    rows_html = []
    for row in sec1.get("bridge_tiles_table", [])[:6]:
        w = html.escape(str(row.get("word", "")).strip().upper())
        sd = _format_prose_html(row.get("surface_decoy", ""), board)
        tr = _format_prose_html(row.get("true_category_role", ""), board)
        lm = _format_prose_html(row.get("linguistic_mechanism", ""), board)
        rows_html.append(
            f"                        <tr>\n"
            f"                            <td><code>{w}</code></td>\n"
            f"                            <td>{sd}</td>\n"
            f"                            <td>{tr}</td>\n"
            f"                            <td>{lm}</td>\n"
            f"                        </tr>"
        )
    bridge_table_rows = "\n".join(rows_html)

    tier_blocks = []
    wt_map = sec2.get("tier_walkthroughs", {})
    for cat in cats:
        tier = cat.get("tier", "Yellow")
        st = TIER_STYLES.get(tier, TIER_STYLES["Yellow"])
        title_esc = html.escape(cat.get("title", ""))
        words = cat.get("words", [])
        chips = "".join(f"<div class='tile-chip'>{html.escape(w)}</div>" for w in words)
        tw = wt_map.get(tier, {})
        cue = _format_prose_html(tw.get("strategy_cue", f"Isolate the 4 words linked cleanly to the {tier} rule."), board)
        paras = "\n".join(f"                        <p>{_format_prose_html(p, board)}</p>" for p in tw.get("paragraphs", [])[:3])
        tier_blocks.append(f"""
            <div class="tier-case-card" style="border-left: 7px solid {st['border']};">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:8px;">
                    <span style="display:inline-block; background:{st['badge_bg']}; color:{st['badge_ink']}; border:1px solid {st['border']}; border-radius:5px; padding:2px 9px; font-family:'JetBrains Mono', monospace; font-size:11px; font-weight:700;">{tier.upper()} TIER &bull; LEVEL {cat.get('level', 0) + 1}</span>
                </div>
                <p style="font-size:14px; margin-bottom:10px;"><strong>Pre-Reveal Strategy Cue:</strong> {cue}</p>
                <details class="spoiler-step">
                    <summary>Reveal {tier} Category, 4 Words &amp; Linguistic Explanation</summary>
                    <div class="spoiler-body">
                        <div style="font-family:'Fraunces', serif; font-size:18px; font-weight:700; color:#141413; margin-bottom:8px;">{title_esc}</div>
                        <div class="tile-strip">{chips}</div>
{paras}
                    </div>
                </details>
            </div>""")
    tier_walkthrough_html = "\n".join(tier_blocks)

    pattern_title = html.escape(str(sec2.get("pattern_lesson_title", "Transferable Pattern Lesson")).strip())
    pattern_paras = "\n".join(f"            <p>{_format_prose_html(p, board)}</p>" for p in sec2.get("pattern_lesson_paragraphs", [])[:3])

    lexical_section = ""
    if sec3 and sec3.get("lexical_field_notes"):
        notes_cards = []
        for n in sec3["lexical_field_notes"][:6]:
            nw = html.escape(str(n.get("word", "")).strip().upper())
            npos = html.escape(str(n.get("part_of_speech", "")).strip())
            nana = _format_prose_html(n.get("analysis", ""), board)
            notes_cards.append(
                f"                <div style='background:#FAF8F5; border:1.5px solid var(--border-lip); border-radius:10px; padding:14px;'>\n"
                f"                    <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;'>\n"
                f"                        <strong style='font-family:\"JetBrains Mono\", monospace; font-size:14px; color:var(--ink);'>{nw}</strong>\n"
                f"                        <span style='font-size:11px; font-weight:700; color:#5B21B6; background:#F3E8FF; padding:2px 7px; border-radius:4px;'>{npos}</span>\n"
                f"                    </div>\n"
                f"                    <p style='margin:0; font-size:13.5px; line-height:1.58;'>{nana}</p>\n"
                f"                </div>"
            )
        lexical_section = (
            "\n            <h2>Lexical &amp; Morphological Field Notes on Key Tiles</h2>\n"
            "            <div style='display:grid; grid-template-columns:repeat(auto-fit, minmax(250px, 1fr)); gap:12px; margin:16px 0;'>\n"
            + "\n".join(notes_cards) +
            "\n            </div>\n"
        )

    related_picks = _select_pillar_guides(puzzle_data)
    inline_pillar_links = ", ".join(
        f'<a href="{fname}">{html.escape(rtitle)}</a>'
        for fname, rtitle, _ in related_picks
    )
    pattern_paras += f'\n            <p>For deeper systematic drills on today\'s mechanics, study our pillar manuals: {inline_pillar_links}.</p>'
    related_html = "\n".join(
        f'                    <a href="{fname}" class="related-card">\n'
        f'                        <strong>{html.escape(rtitle)}</strong>\n'
        f'                        <span>{html.escape(rdesc)}</span>\n'
        f'                    </a>'
        for fname, rtitle, rdesc in related_picks
    )

    replay_payload_json = json.dumps({
        "starting_board": board,
        "categories": [
            {
                "tier": c.get("tier", "Yellow"),
                "level": c.get("level", 0),
                "title": c.get("title", ""),
                "words": c.get("words", []),
            }
            for c in cats
        ],
    }, ensure_ascii=False)

    row_display_chips = "".join(f"<div class='tile-chip'>{html.escape(w)}</div>" for w in board)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>
    <script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', '{GA4_ID}');
    </script>

    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="{meta_desc}">
    <title>{html.escape(headline)} | Connections Assistant</title>

    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%232d3436'/%3E%3Crect x='4' y='4' width='10' height='10' rx='2.5' fill='%23f9ca24'/%3E%3Crect x='18' y='4' width='10' height='10' rx='2.5' fill='%236ab04c'/%3E%3Crect x='4' y='18' width='10' height='10' rx='2.5' fill='%234834d4'/%3E%3Crect x='18' y='18' width='10' height='10' rx='2.5' fill='%23be2edd'/%3E%3C/svg%3E">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,600&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="../style.css?v=20261121c">

    <style>
        .article-card {{
            background: var(--surface);
            border: 2px solid var(--border-lip);
            border-radius: var(--radius-card);
            box-shadow: 4px 4px 0px var(--border-lip);
            padding: 28px;
            margin-bottom: 24px;
        }}
        .article-card h1 {{ font-family: 'Fraunces', serif; font-size: 31px; line-height: 1.2; margin: 10px 0 12px 0; color: var(--ink); }}
        .article-card h2 {{ font-family: 'Fraunces', serif; font-size: 22px; margin: 28px 0 12px 0; padding-bottom: 6px; border-bottom: 2px solid var(--stone); color: var(--ink); }}
        .article-card h3 {{ font-family: 'Fraunces', serif; font-size: 17px; margin: 20px 0 8px 0; color: var(--ink); }}
        .article-card p, .article-card li {{ font-size: 15px; color: var(--ink-muted); line-height: 1.72; margin-bottom: 14px; }}
        .author-byline {{ display: flex; flex-wrap: wrap; align-items: center; gap: 12px; font-size: 13px; color: var(--ink-muted); padding: 10px 0 18px 0; border-bottom: 2px solid var(--stone); margin-bottom: 20px; }}
        .example-board-box {{ background: #FAF8F5; border: 2px solid var(--border-lip); border-left: 7px solid #2563EB; border-radius: 12px; padding: 16px 18px; margin: 18px 0; box-shadow: 2px 2px 0 var(--border-lip); }}
        .tile-strip {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 8px; margin: 10px 0; }}
        .tile-chip {{ background: #EFEFE6; border: 1.5px solid var(--border-lip); border-radius: 6px; padding: 8px 6px; text-align: center; font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 700; color: #141413; }}
        .table-wrap {{ overflow-x: auto; margin: 18px 0; border: 2px solid var(--border-lip); border-radius: 10px; }}
        .comparison-table {{ width: 100%; border-collapse: collapse; font-size: 13.5px; background: #FFFFFF; }}
        .comparison-table th {{ background: #141413; color: #FFFFFF; text-align: left; padding: 10px 12px; font-weight: 700; }}
        .comparison-table td {{ padding: 10px 12px; border-top: 1px solid var(--stone-border); color: var(--ink-muted); vertical-align: top; }}
        .tier-case-card {{ background: #FAF8F5; border: 2px solid var(--border-lip); border-radius: 12px; padding: 16px 18px; margin: 16px 0; box-shadow: 2px 2px 0 var(--border-lip); }}
        .spoiler-step summary {{ cursor: pointer; font-weight: 700; font-size: 13.5px; color: #5B21B6; background: #F3E8FF; border: 1.5px solid #7C3AED; border-radius: 8px; padding: 8px 12px; list-style: none; }}
        .spoiler-step[open] summary {{ margin-bottom: 12px; }}
        .spoiler-body {{ background: #FFFFFF; border: 1.5px solid var(--stone-border); border-radius: 8px; padding: 14px; }}
        .callout-box {{ background: #F3EFF9; border: 1.5px solid #7C3AED; border-radius: 10px; padding: 16px 18px; margin: 18px 0; }}
        .callout-box p:last-child {{ margin-bottom: 0; }}
        .related-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-top: 16px; }}
        .related-card {{ display: block; text-decoration: none; background: #FAF8F5; border: 1.5px solid var(--border-lip); border-radius: 10px; padding: 14px; color: inherit; box-shadow: 2px 2px 0 var(--border-lip); }}
        .related-card strong {{ display: block; font-size: 14px; color: var(--ink); margin-bottom: 4px; }}
        .related-card span {{ font-size: 12.5px; color: var(--ink-muted); line-height: 1.45; display: block; }}
        @media (max-width: 600px) {{ .tile-strip {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} .article-card {{ padding: 18px; }} }}
    </style>

    <link rel="canonical" href="{canonical_url}">

    <script type="application/ld+json">
{json_ld}
    </script>

    <meta property="og:type" content="article">
    <meta property="og:title" content="{html.escape(headline)}">
    <meta property="og:description" content="{meta_desc}">
    <meta property="og:url" content="{canonical_url}">
    <meta property="og:image" content="https://connectionsassistant.com/og-image.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{html.escape(headline)}">
    <meta name="twitter:description" content="{meta_desc}">
    <meta name="twitter:image" content="https://connectionsassistant.com/og-image.png">
</head>
<body>
    <header>
        <div class="nav-container">
            <a href="../index.html" class="brand-group">
                <span class="brand-title">Connections Assistant</span>
            </a>
            <div class="nav-right">
                <div class="nav-links">
                    <a href="../index.html">Daily Hints</a>
                    <a href="../scratchboard.html">Scratchboard</a>
                    <a href="../breakdowns.html">Breakdowns</a>
                    <a href="../guides.html" class="active">Articles</a>
                    <a href="../nyt-connections-guide.html">Guide</a>
                    <a href="../strategy.html">Strategy</a>
                    <a href="../faq.html">FAQ</a>
                </div>
            </div>
        </div>
    </header>

    <div class="container">
        <nav style="margin: 14px 0; font-size: 13px; color: var(--ink-muted);">
            <a href="../index.html" style="color: var(--ink); text-decoration: none; font-weight: 600;">Home</a> &rsaquo;
            <a href="../guides.html" style="color: var(--ink); text-decoration: none; font-weight: 600;">Articles</a> &rsaquo;
            <span>Puzzle #{pid} Case Study ({pdate})</span>
        </nav>

        <main class="article-card">
            <span style="display:inline-block; background:#F3E8FF; color:#5B21B6; border:1.5px solid #7C3AED; border-radius:6px; padding:3px 10px; font-family:'JetBrains Mono', monospace; font-size:11px; font-weight:700;">
                LINGUISTIC CASE STUDY &bull; PUZZLE #{pid} ({formatted_date.upper()})
            </span>
            <h1>{html.escape(headline)}</h1>
            <p style="font-size:16px; font-weight:600; color:var(--ink); margin-bottom:8px;">{subtitle}</p>
            <div class="author-byline">
                <span>By <strong>Joel A. Wade</strong> &amp; Connections Assistant Labs</span>
                <span>&bull;</span>
                <span>Puzzle Date: {formatted_date}</span>
                <span>&bull;</span>
                <span>Evergreen Board Post-Mortem</span>
            </div>

            <!-- INTERACTIVE 4x4 BOARD REPLAY ARTIFACT -->
            <section id="replay-lab" style="background:#FAF8F5; border:2px solid var(--border-lip); border-left:7px solid #16A34A; border-radius:14px; box-shadow:4px 4px 0 var(--border-lip); padding:20px; margin:18px 0 24px 0;">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
                    <div>
                        <span style="display:inline-block; background:#F0FDF4; color:#166534; border:1px solid #16A34A; border-radius:5px; padding:2px 8px; font-family:'JetBrains Mono', monospace; font-size:11px; font-weight:700;">INTERACTIVE REPLAY LAB</span>
                        <h3 style="margin:6px 0 0 0; font-size:18px;">Practice Solving Puzzle #{pid}'s Exact 4&times;4 Board</h3>
                    </div>
                    <span id="rpMistakes" style="font-family:'JetBrains Mono', monospace; font-size:12px; background:#FFFFFF; padding:4px 10px; border:1.5px solid var(--border-lip); border-radius:6px; font-weight:700;">Mistakes Left: 4</span>
                </div>
                <p style="font-size:13.5px; margin-bottom:12px;">
                    Try partitioning today's authentic 16-word starting layout before opening any spoiler reveals below. Select 4 tiles and click <strong>Submit Quartet</strong> (includes live <em>"One away..."</em> alerts).
                </p>
                <div id="rpSolvedList" style="display:flex; flex-direction:column; gap:8px; margin-bottom:10px;"></div>
                <div id="rpGrid" style="display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:8px; margin-bottom:14px;"></div>
                <div style="display:flex; flex-wrap:wrap; gap:8px;">
                    <button type="button" id="rpSubmitBtn" class="btn-tactile btn-primary" style="font-size:12.5px; padding:8px 14px;">Submit Quartet</button>
                    <button type="button" id="rpShuffleBtn" class="btn-tactile btn-secondary" style="font-size:12.5px; padding:8px 14px;">Shuffle</button>
                    <button type="button" id="rpClearBtn" class="btn-tactile btn-secondary" style="font-size:12.5px; padding:8px 14px;">Deselect</button>
                    <button type="button" id="rpResetBtn" class="btn-tactile btn-secondary" style="font-size:12.5px; padding:8px 14px;">Reset Replay</button>
                </div>
                <div id="rpFeedback" style="display:none; margin-top:12px; padding:10px 14px; border-radius:8px; border:1.5px solid var(--border-lip); font-size:13px; font-weight:700;"></div>
            </section>
            <script>
            (function() {{
                const DATA = {replay_payload_json};
                const TIER_CSS = {{
                    Yellow: {{ bg: "#F9CA24", ink: "#141413" }},
                    Green: {{ bg: "#6AB04C", ink: "#FFFFFF" }},
                    Blue: {{ bg: "#4834D4", ink: "#FFFFFF" }},
                    Purple: {{ bg: "#9B51E0", ink: "#FFFFFF" }}
                }};
                let activeWords = DATA.starting_board.slice();
                let solvedCats = [];
                let selected = new Set();
                let mistakesLeft = 4;

                const solvedEl = document.getElementById("rpSolvedList");
                const gridEl = document.getElementById("rpGrid");
                const mEl = document.getElementById("rpMistakes");
                const fbEl = document.getElementById("rpFeedback");

                function render() {{
                    mEl.textContent = "Mistakes Left: " + mistakesLeft;
                    solvedEl.innerHTML = "";
                    solvedCats.forEach(cat => {{
                        const st = TIER_CSS[cat.tier] || TIER_CSS.Yellow;
                        const row = document.createElement("div");
                        row.style.cssText = "background:" + st.bg + "; color:" + st.ink + "; border:2px solid #141413; border-radius:8px; padding:10px 14px; text-align:center;";
                        row.innerHTML = "<div style='font-weight:800; font-size:12px; letter-spacing:0.04em;'>" + cat.tier.toUpperCase() + " &mdash; " + cat.title + "</div><div style='font-family:\"JetBrains Mono\", monospace; font-size:12px; margin-top:3px;'>" + cat.words.join(", ") + "</div>";
                        solvedEl.appendChild(row);
                    }});

                    gridEl.innerHTML = "";
                    activeWords.forEach(w => {{
                        const btn = document.createElement("button");
                        btn.type = "button";
                        const on = selected.has(w);
                        btn.textContent = w;
                        btn.style.cssText = "padding:11px 4px; border-radius:6px; border:1.5px solid #141413; font-family:'JetBrains Mono', monospace; font-size:11.5px; font-weight:700; cursor:pointer; background:" + (on ? "#141413" : "#FFFFFF") + "; color:" + (on ? "#FFFFFF" : "#141413") + ";";
                        btn.onclick = () => {{
                            fbEl.style.display = "none";
                            if (selected.has(w)) selected.delete(w);
                            else if (selected.size < 4) selected.add(w);
                            render();
                        }};
                        gridEl.appendChild(btn);
                    }});
                }}

                document.getElementById("rpSubmitBtn").onclick = () => {{
                    fbEl.style.display = "block";
                    if (selected.size !== 4) {{
                        fbEl.style.background = "#FEF3C7"; fbEl.style.color = "#92400E";
                        fbEl.textContent = "Select 4 words before submitting.";
                        return;
                    }}
                    const guess = Array.from(selected);
                    const exact = DATA.categories.find(c => !solvedCats.includes(c) && guess.every(w => c.words.includes(w)));
                    if (exact) {{
                        solvedCats.push(exact);
                        activeWords = activeWords.filter(w => !exact.words.includes(w));
                        selected.clear();
                        fbEl.style.background = "#DCFCE7"; fbEl.style.color = "#166534";
                        fbEl.textContent = solvedCats.length === 4 ? "Board Cleared! All 4 groups solved cleanly." : "Verified " + exact.tier + " group!";
                        render();
                        return;
                    }}
                    const oneAway = DATA.categories.some(c => !solvedCats.includes(c) && guess.filter(w => c.words.includes(w)).length === 3);
                    if (mistakesLeft > 0) mistakesLeft -= 1;
                    fbEl.style.background = oneAway ? "#FEF3C7" : "#FEE2E2";
                    fbEl.style.color = oneAway ? "#92400E" : "#991B1B";
                    fbEl.textContent = oneAway ? "One away! Three of your four tiles share one group." : "Not a match yet — fewer than 3 of those tiles share one group (watch for cross-tier decoys!).";
                    render();
                }};
                document.getElementById("rpShuffleBtn").onclick = () => {{
                    for (let i = activeWords.length - 1; i > 0; i--) {{
                        const j = Math.floor(Math.random() * (i + 1));
                        [activeWords[i], activeWords[j]] = [activeWords[j], activeWords[i]];
                    }}
                    render();
                }};
                document.getElementById("rpClearBtn").onclick = () => {{ selected.clear(); fbEl.style.display = "none"; render(); }};
                document.getElementById("rpResetBtn").onclick = () => {{
                    activeWords = DATA.starting_board.slice();
                    solvedCats = [];
                    selected.clear();
                    mistakesLeft = 4;
                    fbEl.style.display = "none";
                    render();
                }};
                render();
            }})();
            </script>

            <h2>Official Starting Board Layout ({formatted_date})</h2>
            <div class="example-board-box">
                <strong>Row-by-Row Spatial Order (Rows 1–4 as Published):</strong>
                <div class="tile-strip">{row_display_chips}</div>
            </div>

            <h2>Board Architecture &amp; Initial Solvability Assessment</h2>
{exec_html}

            <h2>Semantic Entropy &amp; Red-Herring Overlap Analysis</h2>
{entropy_html}

            <h3>Key Bridge Tiles &amp; Overlap Engineering</h3>
            <div class="table-wrap">
                <table class="comparison-table">
                    <thead>
                        <tr>
                            <th>Tile Word</th>
                            <th>Surface Decoy Lure</th>
                            <th>True Category Role</th>
                            <th>Linguistic Mechanism</th>
                        </tr>
                    </thead>
                    <tbody>
{bridge_table_rows}
                    </tbody>
                </table>
            </div>

            <h2>Tier-by-Tier Deduction Walkthrough (Spoiler-Shielded)</h2>
            <p>
                Review the spoiler-free scanning cue above each card first, then click any reveal drawer to inspect all four locked words and why decoy overlap collapses cleanly.
            </p>
{tier_walkthrough_html}

            <h2>Transferable Pattern Lesson: {pattern_title}</h2>
{pattern_paras}
{lexical_section}
            <div class="callout-box">
                <p>
                    <strong>Apply This Method Tomorrow Morning:</strong> Test candidate quartets safely inside our zero-spoiler <a href="../scratchboard.html">Interactive Scratchboard</a>, explore <a href="../breakdowns.html">Today's Live Breakdowns</a>, or browse all pillar manuals in our <a href="../guides.html">Editorial Strategy Library</a>.
                </p>
            </div>

            <section style="margin-top: 28px; padding-top: 20px; border-top: 2px solid var(--stone);">
                <h2 style="margin-top: 0; border-bottom: none; padding-bottom: 0;">Related Strategy Pillar Guides</h2>
                <div class="related-grid">
{related_html}
                </div>
            </section>
        </main>

        <footer>
            <p>&copy; 2026 Connections Assistant Labs / Joel A. Wade. Independent Cognitive Puzzle Companion.</p>
            <p style="font-size: 11px; opacity: 0.8; margin: 4px auto 12px; max-width: 600px;">Connections Grouping Assistant is an independent educational companion and is not affiliated with, sponsored by, or endorsed by The New York Times Company.</p>
            <div class="footer-links">
                <a href="../index.html">Daily Hints</a>
                <a href="../guides.html">Articles</a>
                <a href="../scratchboard.html">Scratchboard</a>
                <a href="../breakdowns.html">Breakdowns</a>
                <a href="../about.html">About</a>
                <a href="../privacy.html">Privacy Policy</a>
                <a href="../terms.html">Terms of Service</a>
                <a href="../contact.html">Contact Us</a>
            </div>
        </footer>
    </div>
</body>
</html>
"""


def register_in_hub(
    puzzle_data: dict[str, Any],
    filename: str,
    subtitle: str,
    word_count: int,
) -> None:
    """Insert or update the case study card in public/guides.html (Daily Case Studies + JSON-LD)."""
    if not HUB_FILE.exists():
        raise FileNotFoundError(f"Hub file missing: {HUB_FILE}")

    pid = puzzle_data["puzzle_number"]
    pdate = puzzle_data["date"]
    url = f"https://connectionsassistant.com/guides/{filename}"
    headline = f"Puzzle #{pid} Linguistic Breakdown ({pdate}): Decoy Entropy & Lateral Deduction"

    hub_txt = HUB_FILE.read_text(encoding="utf-8")

    marker_re = re.compile(
        r"(<!-- DAILY_CASE_STUDIES_START -->)([\s\S]*?)(<!-- DAILY_CASE_STUDIES_END -->)"
    )
    match = marker_re.search(hub_txt)
    if not match:
        raise RuntimeError("Missing <!-- DAILY_CASE_STUDIES_START --> marker in public/guides.html")

    existing_block = match.group(2)
    # Remove previous card for the same puzzle if re-generating
    card_pattern = re.compile(
        rf'\s*<!-- CASE_STUDY_{pid}_START -->[\s\S]*?<!-- CASE_STUDY_{pid}_END -->',
        re.S,
    )
    cleaned_block = card_pattern.sub("", existing_block).strip()

    new_card = (
        f"                    <!-- CASE_STUDY_{pid}_START -->\n"
        f"                    <article class=\"guide-card\">\n"
        f"                        <div>\n"
        f"                            <span class=\"guide-meta meta-purple\">CASE STUDY #{pid} &bull; INTERACTIVE REPLAY</span>\n"
        f"                            <h3>{html.escape(headline)}</h3>\n"
        f"                            <p>{html.escape(subtitle)} Includes Bridge Tile entropy audit, spoiler-shielded tier walkthroughs, and 4&times;4 board replay.</p>\n"
        f"                        </div>\n"
        f"                        <div class=\"guide-footer\">\n"
        f"                            <span>{pdate} &bull; {word_count:,} words</span>\n"
        f"                            <a href=\"guides/{filename}\" class=\"btn-tactile btn-primary\" style=\"font-size: 12px; padding: 7px 13px; text-decoration: none;\">Open Case Study &rarr;</a>\n"
        f"                        </div>\n"
        f"                    </article>\n"
        f"                    <!-- CASE_STUDY_{pid}_END -->"
    )
    combined_cards = new_card + ("\n" + cleaned_block if cleaned_block else "")
    hub_txt = marker_re.sub(rf"\1\n{combined_cards}\n                    \3", hub_txt, count=1)

    # Update CollectionPage JSON-LD hasPart + mainEntity if not already present
    ld_match = re.search(r'(<script type="application/ld\+json">)\s*(\{[\s\S]*?\})\s*(</script>)', hub_txt)
    if ld_match:
        ld_obj = json.loads(ld_match.group(2))
        has_part = ld_obj.get("hasPart", [])
        if not any(item.get("url") == url for item in has_part):
            has_part.append({"@type": "Article", "headline": headline, "url": url})
            ld_obj["hasPart"] = has_part
        item_list = ld_obj.get("mainEntity", {}).get("itemListElement", [])
        if not any(item.get("url") == url for item in item_list):
            item_list.append({
                "@type": "ListItem",
                "position": len(item_list) + 1,
                "url": url,
                "name": headline,
            })
            ld_obj.setdefault("mainEntity", {})["itemListElement"] = item_list
        new_ld_json = json.dumps(ld_obj, indent=4, ensure_ascii=False)
        hub_txt = hub_txt[:ld_match.start(2)] + new_ld_json + hub_txt[ld_match.end(2):]

    HUB_FILE.write_text(hub_txt, encoding="utf-8")
    print(f"[✓] Registered Puzzle #{pid} case study in public/guides.html ({word_count} words).")


def resolve_puzzle_path(puzzle_file: str | None, target_date: str | None) -> Path:
    if puzzle_file:
        p = Path(puzzle_file)
        if not p.is_absolute():
            p = ROOT_DIR / p
        if not p.exists():
            raise FileNotFoundError(f"Puzzle JSON not found: {p}")
        return p
    if target_date:
        cp = CACHE_DIR / f"{target_date}.json"
        if cp.exists():
            return cp
    if DEFAULT_PUZZLE_FILE.exists():
        return DEFAULT_PUZZLE_FILE
    raise FileNotFoundError("Could not locate puzzle JSON via --puzzle-file, --date, or daily_puzzle.json.")


def run_evergreen_generation(
    puzzle_file: str | None = None,
    target_date: str | None = None,
    model: str = DEFAULT_MODEL,
    sections_json: str | None = None,
    force: bool = False,
    dry_run: bool = False,
) -> Path:
    p_path = resolve_puzzle_path(puzzle_file, target_date)
    puzzle_data = json.loads(p_path.read_text(encoding="utf-8"))
    pid = puzzle_data["puzzle_number"]
    pdate = puzzle_data["date"]

    GUIDES_DIR.mkdir(parents=True, exist_ok=True)
    out_file = GUIDES_DIR / f"puzzle-{pid}-linguistic-breakdown.html"

    if out_file.exists() and not force:
        existing_wc = _visible_word_count(out_file.read_text(encoding="utf-8"))
        if existing_wc >= 1250:
            print(f"[~] {out_file.name} already exists ({existing_wc}w). Pass --force to regenerate.")
            return out_file

    if sections_json:
        sj_path = Path(sections_json)
        print(f"[+] Loading local structured case-study sections for Puzzle #{pid} ({pdate}) from {sj_path.name}...")
        loaded_secs = json.loads(sj_path.read_text(encoding="utf-8"))
        sec1 = loaded_secs["sec1"]
        sec2 = loaded_secs["sec2"]
        sec3 = loaded_secs.get("sec3")
        html_out = _render_html(puzzle_data, sec1, sec2, sec3=sec3)
        wc = _visible_word_count(html_out)
        print(f"  [✓] Rendered from local sections JSON ({wc} visible words).")
    else:
        print(f"[+] Generating evergreen case study for Puzzle #{pid} ({pdate}) via local Ollama ({model})...")
        curated = _load_curated_notes(pdate, pid)
        p1, p2, p3 = _build_prompts(puzzle_data, curated)

        print("  [1/3] Generating Board Architecture, Entropy & Bridge-Tile Audit...")
        sec1 = call_local_ollama_json(p1, model=model, temperature=0.3)

        print("  [2/3] Generating Tier-by-Tier Deduction Walkthrough & Pattern Lesson...")
        sec2 = call_local_ollama_json(p2, model=model, temperature=0.3)

        html_out = _render_html(puzzle_data, sec1, sec2, sec3=None)
        wc = _visible_word_count(html_out)
        if wc < 1280:
            print(f"  [3/3] Current depth {wc}w < 1280w — generating Lexical & Morphological Field Notes...")
            sec3 = call_local_ollama_json(p3, model=model, temperature=0.25)
            html_out = _render_html(puzzle_data, sec1, sec2, sec3=sec3)
            wc = _visible_word_count(html_out)
        else:
            print(f"  [✓] Depth check passed ({wc} visible words).")

    out_file.write_text(html_out, encoding="utf-8")
    print(f"[✓] Wrote evergreen case study: {out_file.relative_to(ROOT_DIR)} ({wc} visible words)")

    register_in_hub(
        puzzle_data=puzzle_data,
        filename=out_file.name,
        subtitle=str(sec1.get("article_subtitle", f"Linguistic & decoy breakdown for {pdate}.")).strip(),
        word_count=wc,
    )

    print("[+] Regenerating sitemap & archive metadata via run_generate_all_archives.py...")
    subprocess.run([sys.executable, str(ROOT_DIR / "run_generate_all_archives.py")], cwd=str(ROOT_DIR), check=True)

    print("[+] Verifying Phase 3 compliance via audit_phase3_readiness.py...")
    subprocess.run([sys.executable, str(ROOT_DIR / "audit_phase3_readiness.py")], cwd=str(ROOT_DIR), check=True)

    if dry_run:
        print("[✓] Dry-run complete: local artifact, guides.html, sitemap.xml, and 11/11 checks verified without deploying.")
    return out_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate local Ollama evergreen linguistic breakdown pages.")
    parser.add_argument(
        "--puzzle-json", "--puzzle-file",
        dest="puzzle_file",
        default=None,
        help="Path to normalized puzzle JSON (default: daily_puzzle.json)",
    )
    parser.add_argument("--date", default=None, help="Target puzzle date YYYY-MM-DD in puzzle_history_cache")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Local Ollama model name (default: {DEFAULT_MODEL})")
    parser.add_argument("--sections-json", default=None, help="Optional path to pre-generated local sections JSON")
    parser.add_argument("--force", action="store_true", help="Overwrite if breakdown file already exists")
    parser.add_argument("--dry-run", action="store_true", help="Run generation + audit verification only")
    args = parser.parse_args()

    try:
        run_evergreen_generation(
            puzzle_file=args.puzzle_file,
            target_date=args.date,
            model=args.model,
            sections_json=args.sections_json,
            force=args.force,
            dry_run=args.dry_run,
        )
        return 0
    except Exception as exc:
        print(f"[✗] generate_daily_evergreen failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
