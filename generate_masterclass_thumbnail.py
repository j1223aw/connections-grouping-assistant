import asyncio
from datetime import datetime
import json
from pathlib import Path
from playwright.async_api import async_playwright

ROOT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT_DIR / "output_masterclass"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
THUMBNAIL_PATH = OUTPUT_DIR / "today_deep_dive_thumbnail.png"
PUZZLE_FILE = ROOT_DIR / "daily_puzzle.json"

TRAPS_BY_DATE = {
    "2026-12-04": {
        "title": 'The 5-Word "CINEMA & HIERARCHY" Traps',
        "subtitle": "CANNES baits a 5th film tile with CAST & SYNOPSIS, while RANK tempts taxonomy beside ORDER & CLASS:",
        "words": ["CANNES", "RANK", "THROWN", "CAST"],
    },
    "2026-12-03": {
        "title": 'The Row-1 "WASHINGTON SCRAMBLE" Trap',
        "subtitle": "WASHINGTON sits beside SCRAMBLE & SAW NOTHING, while CHOW, PIT & TAXES bait food and civic overlaps:",
        "words": ["WASHINGTON", "SCRAMBLE", "SAW NOTHING", "TAXES"],
    },
    "2026-12-02": {
        "title": 'The Row-1 "SILENCE OF THE LAMBS" Trap',
        "subtitle": "LOTION, BASKET, HOSE & AGAIN quote the famous thriller across Row 1, yet span all 4 color tiers:",
        "words": ["LOTION", "BASKET", "HOSE", "AGAIN"],
    },
    "2026-12-01": {
        "title": 'The 6-Tile "MEDIA & INITIALISM" Trap',
        "subtitle": "CD & LP tempt home media with TV & DVR, while CD also mimics the letter-sound 'seedy' with NV & QT:",
        "words": ["CD", "LP", "TV", "NV"],
    },
    "2026-11-30": {
        "title": 'The 3-Tier "BIRDS & WILDLIFE" Trap',
        "subtitle": "SWAN, HAWK, ROBIN & RACCOON tempt an instant animals group, but span 3 separate color tiers:",
        "words": ["SWAN", "HAWK", "ROBIN", "RACCOON"],
    },
    "2026-11-29": {
        "title": 'The Row-1 "MYTHICAL BEASTS" Trap',
        "subtitle": "MANTICORE, GRIFFIN & ZOOLOGIST bait a creatures group, while HILL & MOUNTAIN CLIMBER tempt hiking:",
        "words": ["MANTICORE", "GRIFFIN", "ZOOLOGIST", "BEAR CRAWL"],
    },
    "2026-11-28": {
        "title": 'The Double "SUNDAE & SEWING" Trap',
        "subtitle": "FUDGE, CHERRY, NUTS & BAR bait a sundae trap, while HEM, DARN, SKIRT & PATCH tempt sewing:",
        "words": ["FUDGE", "CHERRY", "NUTS", "PATCH"],
    },
    "2026-11-27": {
        "title": 'The 4-Word "ROYALTY & RULERS" Trap',
        "subtitle": "These 4 royal words tempt an instant rulers group, but split across 3 different tiers:",
        "words": ["QUEEN", "PRINCE", "MONARCH", "ROYALTY"],
    },
    "2026-11-26": {
        "title": 'The 5th-Word "POP & STUNTS" Trap',
        "subtitle": "BUBBLEGUM baits 'Things Popped', while WHEELIE & DONUTS tempt car stunts with CONVERTIBLE:",
        "words": ["BUBBLEGUM", "WHEELIE", "DONUTS", "COMPACT"],
    },
    "2026-11-25": {
        "title": 'The Sneaky "SKATEPARK & MATH" Trap',
        "subtitle": "HALF-PIPE, RAMP, and OLLIE tempt a skateboarding group, while MEDIAN & PARABOLA bait a math trap:",
        "words": ["HALF-PIPE", "RAMP", "OLLIE", "PARABOLA"],
    },
    "2026-11-24": {
        "title": 'The Sneaky "INSTRUMENTS & AIR PUMPS" Trap',
        "subtitle": "These words tempt an immediate musical instrument & air pump group, but cross slides and pleats:",
        "words": ["ACCORDION", "FIREPLACE BELLOWS", "PAPER FAN", "TROMBONE"],
    },
    "2026-11-23": {
        "title": 'The Sneaky "GREEK ALPHABET" Trap',
        "subtitle": "These 4 words tempt an immediate Greek letters group, but span all 4 color tiers:",
        "words": ["ETA", "IOTA", "LAMBDA", "NU"],
    },
    "2026-11-22": {
        "title": 'The Sneaky "ALPHABET HOMOPHONES" Trap',
        "subtitle": "These 6 words tempt an immediate letter-sound homophone group, but belong to 3 different tiers:",
        "words": ["EYE", "WHY", "TEA", "GEE"],
    },
    "2026-11-21": {
        "title": 'The Sneaky "SCOUT VIRTUES" Trap',
        "subtitle": "These words tempt an immediate Scout law and virtues group, but cross cookies and customer surveys:",
        "words": ["GIRL SCOUT", "COURTESY", "HELPFULNESS", "SATISFACTION"],
    },
    "2026-11-20": {
        "title": 'The 4-Tier "BEAUTY AND THE BEAST" Trap',
        "subtitle": "These 4 words tempt a fake Disney fairy tale category, but each belongs to a completely different color tier:",
        "words": ["BEAST", "CANDELABRA", "CLOCK", "TEACUP"],
    },
    "2026-11-19": {
        "title": 'The 5-Word "SUBTERRANEAN EXCAVATION" Trap',
        "subtitle": "These words tempt an immediate excavation group, but UNDERGROUND belongs to Purple wordplay:",
        "words": ["BORE", "BURROW", "TUNNEL", "UNDERGROUND"],
    },
    "2026-11-18": {
        "title": 'The 4-Tier "MUSTARD TYPES" Trap',
        "subtitle": "These 4 words tempt a fake mustard varieties category, but each belongs to a completely different color tier:",
        "words": ["DIJON", "HONEY", "FRENCH", "YELLOW"],
    },
    "2026-11-17": {
        "title": 'The 4-Tier "BEATLES SONGS" Trap',
        "subtitle": "These 4 words tempt a fake Beatles discography category, but each belongs to a completely different color tier:",
        "words": ["COME TOGETHER", "BLACKBIRD", "HELP", "PENNY LANE"],
    },
    "2026-11-16": {
        "title": 'The Sneaky "FOOD & GROCERY" Trap',
        "subtitle": "These 4 words tempt a fake cooking & ingredients category, but actually cross Summer, Spring, and Winter tiers:",
        "words": ["CHICKEN", "SAUSAGE", "ONION", "MELON"],
    },
    "2026-11-15": {
        "title": 'The Sneaky "RECORDS & ARCHIVES" Trap',
        "subtitle": "These words tempt a fake documentation category, but actually cross Yellow, Green, and Purple tiers:",
        "words": ["ARCHIVE", "RECORD", "HISTORIC", "REGISTRY"],
    },
    "2026-11-14": {
        "title": 'The Sneaky "WARFARE & COMBAT" Trap',
        "subtitle": "These words tempt a fake battle/military category, but actually cross Blue and Purple tiers:",
        "words": ["BATTLE", "STRATEGO", "CHESS", "GO"],
    },
    "2026-11-13": {
        "title": 'The 3-Tier "WATER & OCEAN" Trap',
        "subtitle": "These 4 words tempt a fake water & beach category, but actually cross 3 different color tiers:",
        "words": ["SURF", "WAVES", "WATER SKIER", "BARGE"],
    },
    "2026-11-12": {
        "title": 'The 4-Color "BACK TO THE FUTURE" Trap',
        "subtitle": "These 4 words tempt a fake movie category, but each belongs to a different color tier:",
        "words": ["GREAT SCOTT", "FLUX CAPACITOR", "DOC BROWN", "MARTY MCFLY"],
    },
}


def _merge_auto_staged_traps() -> None:
    meta_file = ROOT_DIR / "curated_daily_metadata.json"
    if not meta_file.exists():
        return
    try:
        store = json.loads(meta_file.read_text(encoding="utf-8").lstrip("\ufeff"))
        for dt_key, rec in store.get("puzzles", {}).items():
            trap = rec.get("thumbnail_trap")
            if isinstance(trap, dict) and dt_key not in TRAPS_BY_DATE:
                TRAPS_BY_DATE[dt_key] = trap
    except Exception:
        pass


_merge_auto_staged_traps()


def build_thumbnail_html(data: dict) -> str:
    pdate = data.get("date", "2026-11-13")
    pid = data.get("id", data.get("puzzle_number", "1251"))

    try:
        dt = datetime.strptime(pdate, "%Y-%m-%d")
        date_pill_str = f"{dt.strftime('%b').upper()} {dt.day}, {dt.year} &bull; #{pid}"
    except Exception:
        date_pill_str = f"{pdate} &bull; #{pid}"

    categories = data.get("categories", [])
    yellow_title = categories[0].get("title", "TIER 1") if len(categories) > 0 else "TIER 1"
    green_title = categories[1].get("title", "TIER 2") if len(categories) > 1 else "TIER 2"
    blue_title = categories[2].get("title", "TIER 3") if len(categories) > 2 else "TIER 3"
    purple_title = categories[3].get("title", "TIER 4") if len(categories) > 3 else "TIER 4"

    trap_info = TRAPS_BY_DATE.get(
        pdate,
        {
            "title": 'The Sneaky Red Herring Trap',
            "subtitle": "Watch out for words that appear to connect before checking all four category themes:",
            "words": ["SURF", "WAVES", "WATER SKIER", "BARGE"],
        },
    )

    trap_tiles_html = "".join(
        f'<div class="decoy-tile">{w}</div>' for w in trap_info["words"]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800;9..144,900&family=JetBrains+Mono:wght@700;800&family=Plus+Jakarta+Sans:wght@700;800;900&display=swap');

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1920px;
    height: 1080px;
    background: #FAF8F5;
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #1A1A1A;
    display: flex;
    flex-direction: column;
    padding: 50px 70px;
    overflow: hidden;
    position: relative;
  }}

  /* Neo-Brutalist Outer Accent Frame */
  .frame-border {{
    position: absolute;
    inset: 20px;
    border: 5px solid #1A1A1A;
    pointer-events: none;
    border-radius: 24px;
  }}

  /* Header Bar */
  .header-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 5px solid #1A1A1A;
    padding-bottom: 24px;
    margin-bottom: 36px;
  }}
  .brand-badge {{
    display: flex;
    align-items: center;
    gap: 16px;
  }}
  .logo-box {{
    background: #1A1A1A;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px;
    font-weight: 800;
    padding: 8px 18px;
    border-radius: 10px;
    letter-spacing: 0.05em;
  }}
  .header-title {{
    font-family: 'Fraunces', serif;
    font-size: 42px;
    font-weight: 900;
    letter-spacing: -0.02em;
  }}
  .date-pill {{
    background: #FFFFFF;
    border: 3.5px solid #1A1A1A;
    box-shadow: 4px 4px 0 #1A1A1A;
    border-radius: 12px;
    padding: 10px 24px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px;
    font-weight: 800;
  }}

  /* Main Split Layout */
  .main-split {{
    display: grid;
    grid-template-columns: 1.05fr 1fr;
    gap: 44px;
    flex: 1;
    align-items: center;
  }}

  /* Left: 4 Tier Stack */
  .tier-stack {{
    display: flex;
    flex-direction: column;
    gap: 20px;
    height: 100%;
    justify-content: center;
  }}
  .tier-row {{
    display: flex;
    align-items: center;
    border: 4.5px solid #1A1A1A;
    border-radius: 18px;
    box-shadow: 7px 7px 0 #1A1A1A;
    padding: 22px 28px;
    font-size: 30px;
    font-weight: 900;
    letter-spacing: -0.01em;
  }}
  .tier-row.yellow {{ background: #F9CA24; color: #1A1A1A; }}
  .tier-row.green  {{ background: #6AB04C; color: #FFFFFF; }}
  .tier-row.blue   {{ background: #4834D4; color: #FFFFFF; }}
  .tier-row.purple {{ background: #BE2EDD; color: #FFFFFF; }}
  
  .tier-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 20px;
    background: rgba(0, 0, 0, 0.18);
    padding: 6px 14px;
    border-radius: 8px;
    margin-right: 22px;
    letter-spacing: 0.05em;
    font-weight: 800;
  }}
  .tier-label {{
    flex: 1;
    font-family: 'Plus Jakarta Sans', sans-serif;
  }}

  /* Right: The High-CTR Decoy Hook Card */
  .decoy-card {{
    background: #FFFFFF;
    border: 5px solid #1A1A1A;
    border-radius: 22px;
    box-shadow: 10px 10px 0 #1A1A1A;
    padding: 36px 36px;
    display: flex;
    flex-direction: column;
    gap: 22px;
  }}
  .alert-badge {{
    background: #FF4757;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 22px;
    font-weight: 900;
    padding: 8px 18px;
    border-radius: 10px;
    display: inline-flex;
    align-items: center;
    gap: 10px;
    align-self: flex-start;
    border: 3px solid #1A1A1A;
  }}
  .decoy-title {{
    font-family: 'Fraunces', serif;
    font-size: 50px;
    line-height: 1.1;
    font-weight: 900;
    letter-spacing: -0.02em;
  }}
  .decoy-subtitle {{
    font-size: 22px;
    color: #555555;
    font-weight: 700;
    line-height: 1.4;
  }}
  .decoy-tiles {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 14px;
    margin-top: 6px;
  }}
  .decoy-tile {{
    background: #FFF3CD;
    border: 3.5px solid #1A1A1A;
    border-radius: 12px;
    box-shadow: 3px 3px 0 #1A1A1A;
    padding: 14px 18px;
    text-align: center;
    font-size: 24px;
    font-weight: 900;
    letter-spacing: 0.03em;
  }}

  .cta-badge {{
    margin-top: 8px;
    background: #1A1A1A;
    color: #FFFFFF;
    border-radius: 14px;
    padding: 14px 24px;
    text-align: center;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 0.02em;
  }}
</style>
</head>
<body>
  <div class="frame-border"></div>

  <!-- Header -->
  <header class="header-bar">
    <div class="brand-badge">
      <div class="logo-box">NYT CONNECTIONS</div>
      <div class="header-title">Full Solution & Word Meanings</div>
    </div>
    <div class="date-pill">{date_pill_str}</div>
  </header>

  <!-- Main Split -->
  <main class="main-split">
    <!-- Left: 4 Tiers -->
    <div class="tier-stack">
      <div class="tier-row yellow">
        <span class="tier-tag">TIER 1</span>
        <span class="tier-label">{yellow_title}</span>
      </div>
      <div class="tier-row green">
        <span class="tier-tag">TIER 2</span>
        <span class="tier-label">{green_title}</span>
      </div>
      <div class="tier-row blue">
        <span class="tier-tag">TIER 3</span>
        <span class="tier-label">{blue_title}</span>
      </div>
      <div class="tier-row purple">
        <span class="tier-tag">TIER 4</span>
        <span class="tier-label">{purple_title}</span>
      </div>
    </div>

    <!-- Right: High-CTR Trap Hook -->
    <div class="decoy-card">
      <div class="alert-badge">⚠️ DECOY TRAP ALERT</div>
      <div class="decoy-title">{trap_info['title']}</div>
      <div class="decoy-subtitle">{trap_info['subtitle']}</div>
      <div class="decoy-tiles">
        {trap_tiles_html}
      </div>
      <div class="cta-badge">STEP-BY-STEP WALKTHROUGH &bull; 16 WORDS</div>
    </div>
  </main>
</body>
</html>
"""


async def generate_thumbnail(puzzle_path: Path = PUZZLE_FILE, output_path: Path | None = None) -> Path:
    out_file = output_path or THUMBNAIL_PATH
    out_file.parent.mkdir(parents=True, exist_ok=True)
    data = {}
    if puzzle_path.exists():
        with open(puzzle_path, "r", encoding="utf-8") as f:
            data = json.load(f)

    html_content = build_thumbnail_html(data)
    print(f"[+] Launching Playwright to render 1920x1080 thumbnail for {data.get('date')} -> {out_file.name}...")
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        await page.set_content(html_content)
        await page.evaluate("() => document.fonts.ready")
        await page.screenshot(path=str(out_file))
        await browser.close()
    print(f"[✓] Masterclass thumbnail successfully rendered: {out_file} ({out_file.stat().st_size} bytes)")
    return out_file


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate Masterclass Thumbnail")
    parser.add_argument("--puzzle-file", type=str, default=str(PUZZLE_FILE), help="Path to puzzle JSON")
    parser.add_argument("--output-path", type=str, default=None, help="Output image file path")
    args = parser.parse_args()

    target_puzzle = Path(args.puzzle_file)
    target_out = Path(args.output_path) if args.output_path else None
    asyncio.run(generate_thumbnail(target_puzzle, target_out))
