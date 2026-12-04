"""
sync_daily_web.py

Automated Multi-Page Banner Sync & breakdowns.html Staging Pipeline.

Responsibilities:
1. Parse daily_puzzle.json to extract the puzzle date, day of the week, and primary decoy trap.
2. Programmatically update announcement banners across:
   - public/index.html
   - public/strategy.html
   - public/faq.html
   - public/nyt-connections-guide.html
   Using the format:
   `Stuck on today's {trap_name}? Watch {day_name}'s breakdown →`
   Ensuring link target is `breakdowns.html#today`.
3. Programmatically stage public/breakdowns.html:
   - Header text: `{day_name}, {formatted_date} • Puzzle #{puzzle_number}`
   - Subtitle: Describing the revealed Purple wordplay category and overlapping decoy trap.
   - YouTube iframe embed target: set to the latest Short ID.
   - Dynamic 16 board tiles and tier legend chips.
4. Optional one-step deployment:
   - Runs `firebase deploy --only hosting` when --deploy is flagged.
   - Supports --dry-run for non-destructive inspection.
"""

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Dict, List, Optional, Tuple


BANNER_PAGES = [
    Path("public/scratchboard.html"),
    Path("public/strategy.html"),
    Path("public/faq.html"),
    Path("public/nyt-connections-guide.html"),
]

# Known curated puzzle metadata for verified breakdowns
CURATED_PUZZLE_METADATA: Dict[str, Dict[str, str]] = {
    "2026-12-04": {
        "trap_name": '5-word "CANNES FILM & TAXONOMY" decoy traps',
        "purple_title": "HOMOPHONES OF SLANG FOR TOILET",
        "decoy_subtitle": 'the interlocking <strong>"CANNES CINEMA &amp; RANK HIERARCHY"</strong> decoy traps',
        "red_herring_advisory": (
            "Today stages two classic 5-word overlaps! First, <em>CANNES</em> sits right beside <em>SYNOPSIS</em> and beneath <em>RUNTIME</em> to bait a "
            "five-tile film guess alongside <em>CAST</em> and <em>RATING</em>. Second, <em>RANK</em> sits right above <em>ORDER</em> near <em>CLASS, FAMILY, and KINGDOM</em> "
            "to tempt a five-word biological hierarchy! In reality, <em>RANK</em> means pungent in Stinky (Yellow), leaving <em>CLASS, FAMILY, KINGDOM, and ORDER</em> "
            "cleanly for Taxonomic Ranks (Blue), while <em>CANNES</em> ('can') joins <em>JAWN, LIEU, and THROWN</em> in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four words that sound identical out loud to playful slang terms for a toilet: "
            "<em>CANNES</em> (can), <em>JAWN</em> (john), <em>LIEU</em> (loo), and <em>THROWN</em> (throne)."
        ),
    },
    "1272": {
        "trap_name": '5-word "CANNES FILM & TAXONOMY" decoy traps',
        "purple_title": "HOMOPHONES OF SLANG FOR TOILET",
        "decoy_subtitle": 'the interlocking <strong>"CANNES CINEMA &amp; RANK HIERARCHY"</strong> decoy traps',
        "red_herring_advisory": (
            "Today stages two classic 5-word overlaps! First, <em>CANNES</em> sits right beside <em>SYNOPSIS</em> and beneath <em>RUNTIME</em> to bait a "
            "five-tile film guess alongside <em>CAST</em> and <em>RATING</em>. Second, <em>RANK</em> sits right above <em>ORDER</em> near <em>CLASS, FAMILY, and KINGDOM</em> "
            "to tempt a five-word biological hierarchy! In reality, <em>RANK</em> means pungent in Stinky (Yellow), leaving <em>CLASS, FAMILY, KINGDOM, and ORDER</em> "
            "cleanly for Taxonomic Ranks (Blue), while <em>CANNES</em> ('can') joins <em>JAWN, LIEU, and THROWN</em> in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four words that sound identical out loud to playful slang terms for a toilet: "
            "<em>CANNES</em> (can), <em>JAWN</em> (john), <em>LIEU</em> (loo), and <em>THROWN</em> (throne)."
        ),
    },
    "2026-12-03": {
        "trap_name": 'Row-1 "WASHINGTON SCRAMBLE & CIVIC" decoy trap',
        "purple_title": "STATE ANAGRAMS",
        "decoy_subtitle": 'the playful <strong>"WASHINGTON SCRAMBLE &amp; KITCHEN"</strong> decoy overlaps',
        "red_herring_advisory": (
            "Look across Row 1: <em>WASHINGTON</em> sits right beside <em>SCRAMBLE</em> and <em>SAW NOTHING</em>—and scrambling the ten letters of "
            "<em>WASHINGTON</em> literally spells <em>SAW NOTHING</em>! Meanwhile, <em>CHOW</em> and <em>PIT</em> tempt a BBQ/food group with "
            "<em>SCRAMBLE, FRY, and BOIL</em>, and <em>WASHINGTON + EAGLE + TAXES</em> tease a U.S. government theme! In reality, <em>DEVIL</em> joins "
            "Yellow (Ways to Prepare an Egg), <em>CHOW</em> and <em>PIT</em> are informal dogs (Green), <em>WASHINGTON</em> is on the $1 bill (Blue), and <em>TAXES</em> unscrambles to Texas (Purple)!"
        ),
        "wordplay_breakdown": (
            "The Purple category scrambles four U.S. state names into everyday words and phrases: "
            "<em>ANIME</em> (Maine), <em>RAN MADLY</em> (Maryland), <em>SAW NOTHING</em> (Washington), and <em>TAXES</em> (Texas)."
        ),
    },
    "1271": {
        "trap_name": 'Row-1 "WASHINGTON SCRAMBLE & CIVIC" decoy trap',
        "purple_title": "STATE ANAGRAMS",
        "decoy_subtitle": 'the playful <strong>"WASHINGTON SCRAMBLE &amp; KITCHEN"</strong> decoy overlaps',
        "red_herring_advisory": (
            "Look across Row 1: <em>WASHINGTON</em> sits right beside <em>SCRAMBLE</em> and <em>SAW NOTHING</em>—and scrambling the ten letters of "
            "<em>WASHINGTON</em> literally spells <em>SAW NOTHING</em>! Meanwhile, <em>CHOW</em> and <em>PIT</em> tempt a BBQ/food group with "
            "<em>SCRAMBLE, FRY, and BOIL</em>, and <em>WASHINGTON + EAGLE + TAXES</em> tease a U.S. government theme! In reality, <em>DEVIL</em> joins "
            "Yellow (Ways to Prepare an Egg), <em>CHOW</em> and <em>PIT</em> are informal dogs (Green), <em>WASHINGTON</em> is on the $1 bill (Blue), and <em>TAXES</em> unscrambles to Texas (Purple)!"
        ),
        "wordplay_breakdown": (
            "The Purple category scrambles four U.S. state names into everyday words and phrases: "
            "<em>ANIME</em> (Maine), <em>RAN MADLY</em> (Maryland), <em>SAW NOTHING</em> (Washington), and <em>TAXES</em> (Texas)."
        ),
    },
    "2026-12-02": {
        "trap_name": 'Row-1 "SILENCE OF THE LAMBS" rainbow trap',
        "purple_title": "STARTING WITH PIECES OF LAND",
        "decoy_subtitle": 'the Row-1 <strong>"SILENCE OF THE LAMBS"</strong> 4-color Rainbow Herring',
        "red_herring_advisory": (
            "Right across Row 1 in exact quote order—<em>LOTION, BASKET, HOSE, and AGAIN</em>—today's board stages a textbook 4-color Rainbow Herring "
            "nodding to The Silence of the Lambs ('puts the lotion in the basket or else it gets the hose again'), while <em>TRACTOR</em> sits beside <em>SHED</em> "
            "to tempt a 5th yard item! Every Row-1 word actually lands in a different color: <em>AGAIN</em> is Yellow, <em>HOSE</em> is Green, "
            "<em>BASKET</em> is Blue (Hot Air Balloon), and <em>LOTION</em> joins <em>TRACTOR</em> in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category hides four real-estate and surveying terms for pieces of land at the very start of unrelated words: "
            "<em>LOTION</em> (lot), <em>PARCELLS</em> (parcel — NFL coach Bill Parcells), <em>PLOTZ</em> (plot), and <em>TRACTOR</em> (tract)."
        ),
    },
    "1270": {
        "trap_name": 'Row-1 "SILENCE OF THE LAMBS" rainbow trap',
        "purple_title": "STARTING WITH PIECES OF LAND",
        "decoy_subtitle": 'the Row-1 <strong>"SILENCE OF THE LAMBS"</strong> 4-color Rainbow Herring',
        "red_herring_advisory": (
            "Right across Row 1 in exact quote order—<em>LOTION, BASKET, HOSE, and AGAIN</em>—today's board stages a textbook 4-color Rainbow Herring "
            "nodding to The Silence of the Lambs ('puts the lotion in the basket or else it gets the hose again'), while <em>TRACTOR</em> sits beside <em>SHED</em> "
            "to tempt a 5th yard item! Every Row-1 word actually lands in a different color: <em>AGAIN</em> is Yellow, <em>HOSE</em> is Green, "
            "<em>BASKET</em> is Blue (Hot Air Balloon), and <em>LOTION</em> joins <em>TRACTOR</em> in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category hides four real-estate and surveying terms for pieces of land at the very start of unrelated words: "
            "<em>LOTION</em> (lot), <em>PARCELLS</em> (parcel — NFL coach Bill Parcells), <em>PLOTZ</em> (plot), and <em>TRACTOR</em> (tract)."
        ),
    },
    "2026-12-01": {
        "trap_name": 'deceptive "HOME MEDIA & INITIALISMS" decoy trap',
        "purple_title": 'WORDS BEFORE "TOWN" IN U.S. GEOGRAPHIC NICKNAMES',
        "decoy_subtitle": 'the interlocking <strong>"HOME MEDIA &amp; LETTER-SOUND"</strong> decoy trap',
        "red_herring_advisory": (
            "Eleven two- and three-letter abbreviations crowd today's grid! First, <em>CD</em> and <em>LP</em> tempt a living-room media group alongside "
            "<em>TV</em> and <em>DVR</em>—and <em>CD</em> even sounds like 'seedy' beside <em>NME, NV, QT, and XL</em>! Meanwhile, <em>NV, MO, and CHI</em> "
            "tease U.S. postal/city codes and <em>SEQUIN + TINSEL</em> sparkle like holiday trim. In reality, <em>CD</em> and <em>LP</em> join <em>SEQUIN</em> and <em>WASHER</em> "
            "as Round Flat Things with a Hole in the Middle (Green), leaving <em>DVR, PC, TABLET, and TV</em> for Home Electronics (Yellow) and freeing <em>CHI, MO, and TINSEL</em> for Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four prefixes that precede 'TOWN' in classic American geographic nicknames: "
            "<em>BEANTOWN</em> (Boston), <em>CHI-TOWN</em> (Chicago), <em>MOTOWN</em> (Detroit), and <em>TINSELTOWN</em> (Hollywood)."
        ),
    },
    "1269": {
        "trap_name": 'deceptive "HOME MEDIA & INITIALISMS" decoy trap',
        "purple_title": 'WORDS BEFORE "TOWN" IN U.S. GEOGRAPHIC NICKNAMES',
        "decoy_subtitle": 'the interlocking <strong>"HOME MEDIA &amp; LETTER-SOUND"</strong> decoy trap',
        "red_herring_advisory": (
            "Eleven two- and three-letter abbreviations crowd today's grid! First, <em>CD</em> and <em>LP</em> tempt a living-room media group alongside "
            "<em>TV</em> and <em>DVR</em>—and <em>CD</em> even sounds like 'seedy' beside <em>NME, NV, QT, and XL</em>! Meanwhile, <em>NV, MO, and CHI</em> "
            "tease U.S. postal/city codes and <em>SEQUIN + TINSEL</em> sparkle like holiday trim. In reality, <em>CD</em> and <em>LP</em> join <em>SEQUIN</em> and <em>WASHER</em> "
            "as Round Flat Things with a Hole in the Middle (Green), leaving <em>DVR, PC, TABLET, and TV</em> for Home Electronics (Yellow) and freeing <em>CHI, MO, and TINSEL</em> for Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four prefixes that precede 'TOWN' in classic American geographic nicknames: "
            "<em>BEANTOWN</em> (Boston), <em>CHI-TOWN</em> (Chicago), <em>MOTOWN</em> (Detroit), and <em>TINSELTOWN</em> (Hollywood)."
        ),
    },
    "2026-11-30": {
        "trap_name": 'deceptive "BIRDS & TRASH PANDA" decoy trap',
        "purple_title": "___ DIVE",
        "decoy_subtitle": 'the tempting <strong>"BIRDS &amp; BACKYARD WILDLIFE"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>SWAN, HAWK, ROBIN, and RACCOON</em> sit across the top two rows to bait an immediate birds and woodland wildlife guess, "
            "while <em>RACCOON + DUMPSTER</em> tease a 'trash panda' link! In reality, every single bird belongs to a different tier: "
            "<em>HAWK</em> means Sell (Yellow), <em>ROBIN</em> wears a domino mask in They Have Eye Masks (Blue) alongside <em>RACCOON</em>, "
            "and <em>SWAN</em> joins <em>DUMPSTER</em> in ___ Dive (Purple)!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four words that precede 'DIVE' to form familiar compounds and actions: "
            "<em>DUMPSTER DIVE</em>, <em>SCUBA DIVE</em>, <em>STAGE DIVE</em>, and <em>SWAN DIVE</em>."
        ),
    },
    "1268": {
        "trap_name": 'deceptive "BIRDS & TRASH PANDA" decoy trap',
        "purple_title": "___ DIVE",
        "decoy_subtitle": 'the tempting <strong>"BIRDS &amp; BACKYARD WILDLIFE"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>SWAN, HAWK, ROBIN, and RACCOON</em> sit across the top two rows to bait an immediate birds and woodland wildlife guess, "
            "while <em>RACCOON + DUMPSTER</em> tease a 'trash panda' link! In reality, every single bird belongs to a different tier: "
            "<em>HAWK</em> means Sell (Yellow), <em>ROBIN</em> wears a domino mask in They Have Eye Masks (Blue) alongside <em>RACCOON</em>, "
            "and <em>SWAN</em> joins <em>DUMPSTER</em> in ___ Dive (Purple)!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four words that precede 'DIVE' to form familiar compounds and actions: "
            "<em>DUMPSTER DIVE</em>, <em>SCUBA DIVE</em>, <em>STAGE DIVE</em>, and <em>SWAN DIVE</em>."
        ),
    },
    "2026-11-29": {
        "trap_name": 'deceptive "MYTHICAL BEASTS & HIKING" decoy trap',
        "purple_title": "ENDING IN WORDS FOR THE MAIN IDEA",
        "decoy_subtitle": 'the tempting <strong>"MYTHICAL BEASTS &amp; ANIMALS"</strong> decoy trap',
        "red_herring_advisory": (
            "Right across the top row, <em>MANTICORE, GRIFFIN, and ZOOLOGIST</em> (plus <em>BEAR CRAWL</em>) scream mythical creatures and wildlife, "
            "while <em>HILL and MOUNTAIN CLIMBER</em> bait an elevation overlap and <em>BURPEE + BELCHER</em> tease a burp gag! "
            "Instead, <em>GRIFFIN, HILL, and BELCHER</em> are Cartoon Family Surnames (Blue), "
            "<em>BEAR CRAWL, BURPEE, and MOUNTAIN CLIMBER</em> are Bodyweight Exercises (Yellow), and both <em>MANTICORE</em> and <em>ZOOLOGIST</em> belong in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category hides four synonyms for 'the main idea' across the closing letters of otherwise unrelated words: "
            "<em>DEMEANING</em> (ends in 'meaning'), <em>DISAPPOINT</em> (ends in 'point'), "
            "<em>MANTICORE</em> (ends in 'core'), and <em>ZOOLOGIST</em> (ends in 'gist')."
        ),
    },
    "1267": {
        "trap_name": 'deceptive "MYTHICAL BEASTS & HIKING" decoy trap',
        "purple_title": "ENDING IN WORDS FOR THE MAIN IDEA",
        "decoy_subtitle": 'the tempting <strong>"MYTHICAL BEASTS &amp; ANIMALS"</strong> decoy trap',
        "red_herring_advisory": (
            "Right across the top row, <em>MANTICORE, GRIFFIN, and ZOOLOGIST</em> (plus <em>BEAR CRAWL</em>) scream mythical creatures and wildlife, "
            "while <em>HILL and MOUNTAIN CLIMBER</em> bait an elevation overlap and <em>BURPEE + BELCHER</em> tease a burp gag! "
            "Instead, <em>GRIFFIN, HILL, and BELCHER</em> are Cartoon Family Surnames (Blue), "
            "<em>BEAR CRAWL, BURPEE, and MOUNTAIN CLIMBER</em> are Bodyweight Exercises (Yellow), and both <em>MANTICORE</em> and <em>ZOOLOGIST</em> belong in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category hides four synonyms for 'the main idea' across the closing letters of otherwise unrelated words: "
            "<em>DEMEANING</em> (ends in 'meaning'), <em>DISAPPOINT</em> (ends in 'point'), "
            "<em>MANTICORE</em> (ends in 'core'), and <em>ZOOLOGIST</em> (ends in 'gist')."
        ),
    },
    "2026-11-28": {
        "trap_name": 'double "SUNDAE & SEWING" decoy trap',
        "purple_title": "SOUL ___",
        "decoy_subtitle": 'the double <strong>"ICE CREAM SUNDAE &amp; SEWING"</strong> decoy trap',
        "red_herring_advisory": (
            "Today sets a wicked double 4-word trap! First, <em>FUDGE, CHERRY, NUTS, and BAR</em> scream ice cream sundae toppings—"
            "yet <em>FUDGE and NUTS</em> are Mild Oaths (Yellow) while <em>CHERRY and BAR</em> are Slot Machine Symbols (Blue). "
            "Second, <em>HEM, DARN, SKIRT, and PATCH</em> look like an airtight sewing group—yet <em>DARN</em> is Yellow, "
            "<em>HEM and SKIRT</em> mean Edge (Green), and <em>PATCH</em> belongs in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four words that follow 'SOUL' to form iconic cultural compounds and idioms: "
            "<em>SOUL FOOD</em>, <em>SOUL MATE</em>, <em>SOUL MUSIC</em>, and <em>SOUL PATCH</em> (the jazz-era tuft of hair beneath the lower lip)."
        ),
    },
    "1266": {
        "trap_name": 'double "SUNDAE & SEWING" decoy trap',
        "purple_title": "SOUL ___",
        "decoy_subtitle": 'the double <strong>"ICE CREAM SUNDAE &amp; SEWING"</strong> decoy trap',
        "red_herring_advisory": (
            "Today sets a wicked double 4-word trap! First, <em>FUDGE, CHERRY, NUTS, and BAR</em> scream ice cream sundae toppings—"
            "yet <em>FUDGE and NUTS</em> are Mild Oaths (Yellow) while <em>CHERRY and BAR</em> are Slot Machine Symbols (Blue). "
            "Second, <em>HEM, DARN, SKIRT, and PATCH</em> look like an airtight sewing group—yet <em>DARN</em> is Yellow, "
            "<em>HEM and SKIRT</em> mean Edge (Green), and <em>PATCH</em> belongs in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four words that follow 'SOUL' to form iconic cultural compounds and idioms: "
            "<em>SOUL FOOD</em>, <em>SOUL MATE</em>, <em>SOUL MUSIC</em>, and <em>SOUL PATCH</em> (the jazz-era tuft of hair beneath the lower lip)."
        ),
    },
    "2026-11-27": {
        "trap_name": 'deceptive "ROYALTY & HOLIDAY" decoy trap',
        "purple_title": "ASSOCIATED WITH THE COLOR PURPLE",
        "decoy_subtitle": 'the tempting <strong>"ROYALTY &amp; RULERS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>QUEEN, PRINCE, MONARCH, and ROYALTY</em> sit clustered on the board to bait an instant royal titles guess, "
            "while <em>MISTLETOE, KISS, and VIXEN</em> tempt a holiday theme! In reality, <em>QUEEN</em> belongs to Female Animals (Green — female cat / bee), "
            "<em>MONARCH</em> belongs to Ending in Parts of the Foot (Blue — ends in 'arch'), and only <em>PRINCE and ROYALTY</em> "
            "belong to Associated with the Color Purple (Purple)!"
        ),
        "wordplay_breakdown": (
            "Today delivers a double treat: Blue hides parts of the foot at the end of <em>CAMISOLE</em> (sole), <em>MISTLETOE</em> (toe), "
            "<em>MONARCH</em> (arch), and <em>PINWHEEL</em> (heel), while Purple goes full meta around the color purple itself: "
            "<em>ALICE WALKER</em> (The Color Purple), <em>FLOWERY LANGUAGE</em> ('purple prose'), <em>PRINCE</em> (Purple Rain), and <em>ROYALTY</em> (royal/Tyrian purple)."
        ),
    },
    "1265": {
        "trap_name": 'deceptive "ROYALTY & HOLIDAY" decoy trap',
        "purple_title": "ASSOCIATED WITH THE COLOR PURPLE",
        "decoy_subtitle": 'the tempting <strong>"ROYALTY &amp; RULERS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>QUEEN, PRINCE, MONARCH, and ROYALTY</em> sit clustered on the board to bait an instant royal titles guess, "
            "while <em>MISTLETOE, KISS, and VIXEN</em> tempt a holiday theme! In reality, <em>QUEEN</em> belongs to Female Animals (Green — female cat / bee), "
            "<em>MONARCH</em> belongs to Ending in Parts of the Foot (Blue — ends in 'arch'), and only <em>PRINCE and ROYALTY</em> "
            "belong to Associated with the Color Purple (Purple)!"
        ),
        "wordplay_breakdown": (
            "Today delivers a double treat: Blue hides parts of the foot at the end of <em>CAMISOLE</em> (sole), <em>MISTLETOE</em> (toe), "
            "<em>MONARCH</em> (arch), and <em>PINWHEEL</em> (heel), while Purple goes full meta around the color purple itself: "
            "<em>ALICE WALKER</em> (The Color Purple), <em>FLOWERY LANGUAGE</em> ('purple prose'), <em>PRINCE</em> (Purple Rain), and <em>ROYALTY</em> (royal/Tyrian purple)."
        ),
    },
    "2026-11-26": {
        "trap_name": 'deceptive "POP & CAR STUNTS" decoy trap',
        "purple_title": "THINGS THAT ARE POPPED",
        "decoy_subtitle": 'the tempting <strong>"BUBBLEGUM &amp; CAR STUNTS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>BUBBLEGUM</em> is a classic 5th-word red herring for <em>Things That Are Popped</em> (Purple), "
            "while <em>WHEELIE and DONUTS</em> tempt a vehicle stunts category alongside <em>CONVERTIBLE</em> and <em>MANUAL</em>, "
            "and <em>BLUSH + COMPACT</em> bait a cosmetics trap! In reality, <em>BUBBLEGUM and BLUSH</em> are Shades of Pink (Yellow), "
            "<em>COMPACT</em> is a Kind of Car (Green), <em>DONUTS</em> belongs to Things Homer Simpson Likes (Blue), "
            "and <em>WHEELIE</em> completes Things That Are Popped (Purple)!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four completely unrelated idioms and actions that all take the verb 'pop': "
            "<em>BOTTLE OF CHAMPAGNE</em> (pop a bottle), <em>POPCORN</em> (pop popcorn), "
            "<em>THE QUESTION</em> (pop the question), and <em>WHEELIE</em> (pop a wheelie)."
        ),
    },
    "1264": {
        "trap_name": 'deceptive "POP & CAR STUNTS" decoy trap',
        "purple_title": "THINGS THAT ARE POPPED",
        "decoy_subtitle": 'the tempting <strong>"BUBBLEGUM &amp; CAR STUNTS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>BUBBLEGUM</em> is a classic 5th-word red herring for <em>Things That Are Popped</em> (Purple), "
            "while <em>WHEELIE and DONUTS</em> tempt a vehicle stunts category alongside <em>CONVERTIBLE</em> and <em>MANUAL</em>, "
            "and <em>BLUSH + COMPACT</em> bait a cosmetics trap! In reality, <em>BUBBLEGUM and BLUSH</em> are Shades of Pink (Yellow), "
            "<em>COMPACT</em> is a Kind of Car (Green), <em>DONUTS</em> belongs to Things Homer Simpson Likes (Blue), "
            "and <em>WHEELIE</em> completes Things That Are Popped (Purple)!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four completely unrelated idioms and actions that all take the verb 'pop': "
            "<em>BOTTLE OF CHAMPAGNE</em> (pop a bottle), <em>POPCORN</em> (pop popcorn), "
            "<em>THE QUESTION</em> (pop the question), and <em>WHEELIE</em> (pop a wheelie)."
        ),
    },
    "2026-11-25": {
        "trap_name": 'deceptive "SKATEBOARDING & MATH" decoy trap',
        "purple_title": "DOGS BREEDS MINUS FIRST LETTER",
        "decoy_subtitle": 'the tempting <strong>"SKATEPARK &amp; GEOMETRY"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>HALF-PIPE, RAMP, and OLLIE</em> immediately bait solvers into hunting for a fourth skateboarding term, "
            "while <em>MEDIAN, PARABOLA, and DIMENSIONS</em> tempt a math and geometry grouping! "
            "However, <em>HALF-PIPE</em> and <em>PARABOLA</em> belong to U-Shaped Things (Green), "
            "<em>RAMP</em> and <em>MEDIAN</em> are Parts of a Freeway (Yellow), <em>DIMENSIONS</em> is a Rug Specification (Blue), "
            "and <em>OLLIE</em> is actually a truncated dog breed (c-OLLIE) in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category takes four iconic dog breeds and lops off their very first letter: "
            "<em>EAGLE</em> (Beagle minus B), <em>OBERMAN</em> (Doberman minus D), "
            "<em>OLLIE</em> (Collie minus C), and <em>OODLE</em> (Poodle minus P)."
        ),
    },
    "1263": {
        "trap_name": 'deceptive "SKATEBOARDING & MATH" decoy trap',
        "purple_title": "DOGS BREEDS MINUS FIRST LETTER",
        "decoy_subtitle": 'the tempting <strong>"SKATEPARK &amp; GEOMETRY"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>HALF-PIPE, RAMP, and OLLIE</em> immediately bait solvers into hunting for a fourth skateboarding term, "
            "while <em>MEDIAN, PARABOLA, and DIMENSIONS</em> tempt a math and geometry grouping! "
            "However, <em>HALF-PIPE</em> and <em>PARABOLA</em> belong to U-Shaped Things (Green), "
            "<em>RAMP</em> and <em>MEDIAN</em> are Parts of a Freeway (Yellow), <em>DIMENSIONS</em> is a Rug Specification (Blue), "
            "and <em>OLLIE</em> is actually a truncated dog breed (c-OLLIE) in Purple!"
        ),
        "wordplay_breakdown": (
            "The Purple category takes four iconic dog breeds and lops off their very first letter: "
            "<em>EAGLE</em> (Beagle minus B), <em>OBERMAN</em> (Doberman minus D), "
            "<em>OLLIE</em> (Collie minus C), and <em>OODLE</em> (Poodle minus P)."
        ),
    },
    "2026-11-24": {
        "trap_name": 'deceptive "EXPANDING AIR & INSTRUMENTS" decoy trap',
        "purple_title": "THINGS THAT FORM CHAINS",
        "decoy_subtitle": 'the tempting <strong>"EXPANDING AIR & INSTRUMENTS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE</em> tempt an intuitive musical instrument and expandable air pump grouping! "
            "However, <em>TROMBONE</em> belongs to Things with Slides (Blue), while <em>ACCORDION, FIREPLACE BELLOWS, and PAPER FAN</em> "
            "belong to Things with Pleated Folds (Green) alongside <em>CUPCAKE LINER</em>. Grouping instruments together burns an instant guess!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four wildly distinct entities across biology, commerce, hardware, and geography that are each famously defined by forming chains: "
            "<em>AMINO ACID</em> (amino acid / polypeptide chain), <em>BIG BOX STORE</em> (retail chain store), "
            "<em>LINK</em> (chain link), and <em>MOUNTAIN</em> (mountain chain / range)."
        ),
    },
    "1262": {
        "trap_name": 'deceptive "EXPANDING AIR & INSTRUMENTS" decoy trap',
        "purple_title": "THINGS THAT FORM CHAINS",
        "decoy_subtitle": 'the tempting <strong>"EXPANDING AIR & INSTRUMENTS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE</em> tempt an intuitive musical instrument and expandable air pump grouping! "
            "However, <em>TROMBONE</em> belongs to Things with Slides (Blue), while <em>ACCORDION, FIREPLACE BELLOWS, and PAPER FAN</em> "
            "belong to Things with Pleated Folds (Green) alongside <em>CUPCAKE LINER</em>. Grouping instruments together burns an instant guess!"
        ),
        "wordplay_breakdown": (
            "The Purple category unites four wildly distinct entities across biology, commerce, hardware, and geography that are each famously defined by forming chains: "
            "<em>AMINO ACID</em> (amino acid / polypeptide chain), <em>BIG BOX STORE</em> (retail chain store), "
            "<em>LINK</em> (chain link), and <em>MOUNTAIN</em> (mountain chain / range)."
        ),
    },
    "2026-11-23": {
        "trap_name": 'deceptive "GREEK LETTERS" decoy trap',
        "purple_title": "STARTING WITH BABY ANIMALS",
        "decoy_subtitle": 'the tempting <strong>"GREEK ALPHABET LETTERS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>ETA, IOTA, LAMBDA, and NU</em> form an irresistible decoy trap of four Greek alphabet letters! "
            "However, <em>ETA</em> belongs to Navigation App Info (Green), <em>IOTA</em> belongs to Tiny Amount (Yellow), "
            "<em>NU</em> belongs to Metal Subgenres (Blue / Nu-metal), and only <em>LAMBDA</em> belongs to "
            "Starting with Baby Animals (Purple / Lamb). Grouping them together burns an instant guess!"
        ),
        "wordplay_breakdown": (
            "The Purple category conceals young, juvenile animal names hidden across the first 3 to 4 letters of each word: "
            "<em>CHICKPEA</em> (starts with 'Chick'), <em>CUBISM</em> (starts with 'Cub'), "
            "<em>LAMBDA</em> (starts with 'Lamb'), and <em>PUPIL</em> (starts with 'Pup')."
        ),
    },
    "1261": {
        "trap_name": 'deceptive "GREEK LETTERS" decoy trap',
        "purple_title": "STARTING WITH BABY ANIMALS",
        "decoy_subtitle": 'the tempting <strong>"GREEK ALPHABET LETTERS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>ETA, IOTA, LAMBDA, and NU</em> form an irresistible decoy trap of four Greek alphabet letters! "
            "However, <em>ETA</em> belongs to Navigation App Info (Green), <em>IOTA</em> belongs to Tiny Amount (Yellow), "
            "<em>NU</em> belongs to Metal Subgenres (Blue / Nu-metal), and only <em>LAMBDA</em> belongs to "
            "Starting with Baby Animals (Purple / Lamb). Grouping them together burns an instant guess!"
        ),
        "wordplay_breakdown": (
            "The Purple category conceals young, juvenile animal names hidden across the first 3 to 4 letters of each word: "
            "<em>CHICKPEA</em> (starts with 'Chick'), <em>CUBISM</em> (starts with 'Cub'), "
            "<em>LAMBDA</em> (starts with 'Lamb'), and <em>PUPIL</em> (starts with 'Pup')."
        ),
    },
    "2026-11-22": {
        "trap_name": 'sneaky "ALPHABET HOMOPHONES" decoy trap',
        "purple_title": "HOMOPHONES OF PRONOUNS",
        "decoy_subtitle": 'the tempting <strong>"ALPHABET LETTER HOMOPHONES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>EYE, WHY, TEA, GEE, SEA, and EWE</em> immediately tempt an alphabet letter homophone grouping (I, Y, T, G, C, U)! "
            "However, <em>TEA</em> belongs to Bubble ___ (Blue), <em>SEA</em> belongs to Multitude (Yellow), "
            "<em>GEE</em> and <em>WHY</em> belong to Interjections (Green), and only <em>EYE</em> and <em>EWE</em> "
            "pair with <em>HEE</em> and <em>WEE</em> as Pronoun Homophones (Purple). "
            "Also beware of liquid and water overlaps with <em>SEA, BATH, TEA, and WELL</em>!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that sound identical out loud to English personal pronouns: "
            "<em>EWE</em> (sounds like 'you'), <em>EYE</em> (sounds like 'I'), "
            "<em>HEE</em> (sounds like 'he'), and <em>WEE</em> (sounds like 'we')."
        ),
    },
    "1260": {
        "trap_name": 'sneaky "ALPHABET HOMOPHONES" decoy trap',
        "purple_title": "HOMOPHONES OF PRONOUNS",
        "decoy_subtitle": 'the tempting <strong>"ALPHABET LETTER HOMOPHONES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>EYE, WHY, TEA, GEE, SEA, and EWE</em> immediately tempt an alphabet letter homophone grouping (I, Y, T, G, C, U)! "
            "However, <em>TEA</em> belongs to Bubble ___ (Blue), <em>SEA</em> belongs to Multitude (Yellow), "
            "<em>GEE</em> and <em>WHY</em> belong to Interjections (Green), and only <em>EYE</em> and <em>EWE</em> "
            "pair with <em>HEE</em> and <em>WEE</em> as Pronoun Homophones (Purple). "
            "Also beware of liquid and water overlaps with <em>SEA, BATH, TEA, and WELL</em>!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that sound identical out loud to English personal pronouns: "
            "<em>EWE</em> (sounds like 'you'), <em>EYE</em> (sounds like 'I'), "
            "<em>HEE</em> (sounds like 'he'), and <em>WEE</em> (sounds like 'we')."
        ),
    },
    "1370": {
        "trap_name": 'sneaky "ALPHABET HOMOPHONES" decoy trap',
        "purple_title": "HOMOPHONES OF PRONOUNS",
        "decoy_subtitle": 'the tempting <strong>"ALPHABET LETTER HOMOPHONES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>EYE, WHY, TEA, GEE, SEA, and EWE</em> immediately tempt an alphabet letter homophone grouping (I, Y, T, G, C, U)! "
            "However, <em>TEA</em> belongs to Bubble ___ (Blue), <em>SEA</em> belongs to Multitude (Yellow), "
            "<em>GEE</em> and <em>WHY</em> belong to Interjections (Green), and only <em>EYE</em> and <em>EWE</em> "
            "pair with <em>HEE</em> and <em>WEE</em> as Pronoun Homophones (Purple). "
            "Also beware of liquid and water overlaps with <em>SEA, BATH, TEA, and WELL</em>!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that sound identical out loud to English personal pronouns: "
            "<em>EWE</em> (sounds like 'you'), <em>EYE</em> (sounds like 'I'), "
            "<em>HEE</em> (sounds like 'he'), and <em>WEE</em> (sounds like 'we')."
        ),
    },
    "2026-11-21": {
        "trap_name": 'sneaky "SCOUT VIRTUES" decoy trap',
        "purple_title": "HOLD YOUR ___",
        "decoy_subtitle": 'the tempting <strong>"SCOUT LAW & VIRTUES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>GIRL SCOUT, COURTESY, and HELPFULNESS</em> immediately tempt an everyday Scout Law or civic virtues theme! "
            "However, <em>GIRL SCOUT</em> belongs to Kinds of Cookies (Yellow), while <em>COURTESY</em> and <em>HELPFULNESS</em> "
            "belong to Things Rated in a Customer Survey (Green). "
            "Also beware of false dessert ingredient overlaps with <em>BUTTER, SUGAR, and FOOL</em>!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that naturally follow the common verbal idiom 'HOLD YOUR': "
            "<em>HOLD YOUR BREATH</em>, <em>HOLD YOUR HORSES</em>, <em>HOLD YOUR OWN</em>, and <em>HOLD YOUR TONGUE</em>."
        ),
    },
    "1259": {
        "trap_name": 'sneaky "SCOUT VIRTUES" decoy trap',
        "purple_title": "HOLD YOUR ___",
        "decoy_subtitle": 'the tempting <strong>"SCOUT LAW & VIRTUES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>GIRL SCOUT, COURTESY, and HELPFULNESS</em> immediately tempt an everyday Scout Law or civic virtues theme! "
            "However, <em>GIRL SCOUT</em> belongs to Kinds of Cookies (Yellow), while <em>COURTESY</em> and <em>HELPFULNESS</em> "
            "belong to Things Rated in a Customer Survey (Green). "
            "Also beware of false dessert ingredient overlaps with <em>BUTTER, SUGAR, and FOOL</em>!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that naturally follow the common verbal idiom 'HOLD YOUR': "
            "<em>HOLD YOUR BREATH</em>, <em>HOLD YOUR HORSES</em>, <em>HOLD YOUR OWN</em>, and <em>HOLD YOUR TONGUE</em>."
        ),
    },
    "1371": {
        "trap_name": 'sneaky "SCOUT VIRTUES" decoy trap',
        "purple_title": "HOLD YOUR ___",
        "decoy_subtitle": 'the tempting <strong>"SCOUT LAW & VIRTUES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>GIRL SCOUT, COURTESY, and HELPFULNESS</em> immediately tempt an everyday Scout Law or civic virtues theme! "
            "However, <em>GIRL SCOUT</em> belongs to Kinds of Cookies (Yellow), while <em>COURTESY</em> and <em>HELPFULNESS</em> "
            "belong to Things Rated in a Customer Survey (Green). "
            "Also beware of false dessert ingredient overlaps with <em>BUTTER, SUGAR, and FOOL</em>!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that naturally follow the common verbal idiom 'HOLD YOUR': "
            "<em>HOLD YOUR BREATH</em>, <em>HOLD YOUR HORSES</em>, <em>HOLD YOUR OWN</em>, and <em>HOLD YOUR TONGUE</em>."
        ),
    },
    "2026-11-20": {
        "trap_name": '4-tier "BEAUTY & THE BEAST" decoy trap',
        "purple_title": "ENDING IN LINGERIE",
        "decoy_subtitle": 'the tempting 4-tier <strong>"BEAUTY AND THE BEAST"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>BEAST, CANDELABRA, CLOCK, and TEACUP</em> immediately tempt a Disney fairy tale character grouping! "
            "However, each tile belongs to a completely different tier: "
            "<em>BEAST</em> is a Person Who Excels at Something (Yellow), "
            "<em>CLOCK</em> is Notice (Green), "
            "<em>TEACUP</em> is Descriptors for Small Animals (Blue), "
            "and <em>CANDELABRA</em> ends in Lingerie (Purple). "
            "Also beware of false miniature and toy dog-breed overlaps across categories!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that end with items of women's undergarments or lingerie: "
            "<em>CANDELABRA</em> (ends in 'bra'), <em>COWSLIP</em> (ends in 'slip'), "
            "<em>DIPHTHONG</em> (ends in 'thong'), and <em>STUTTGARTER</em> (ends in 'garter')."
        ),
    },
    "1258": {
        "trap_name": '4-tier "BEAUTY & THE BEAST" decoy trap',
        "purple_title": "ENDING IN LINGERIE",
        "decoy_subtitle": 'the tempting 4-tier <strong>"BEAUTY AND THE BEAST"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>BEAST, CANDELABRA, CLOCK, and TEACUP</em> immediately tempt a Disney fairy tale character grouping! "
            "However, each tile belongs to a completely different tier: "
            "<em>BEAST</em> is a Person Who Excels at Something (Yellow), "
            "<em>CLOCK</em> is Notice (Green), "
            "<em>TEACUP</em> is Descriptors for Small Animals (Blue), "
            "and <em>CANDELABRA</em> ends in Lingerie (Purple). "
            "Also beware of false miniature and toy dog-breed overlaps across categories!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that end with items of women's undergarments or lingerie: "
            "<em>CANDELABRA</em> (ends in 'bra'), <em>COWSLIP</em> (ends in 'slip'), "
            "<em>DIPHTHONG</em> (ends in 'thong'), and <em>STUTTGARTER</em> (ends in 'garter')."
        ),
    },
    "1364": {
        "trap_name": '4-tier "BEAUTY & THE BEAST" decoy trap',
        "purple_title": "ENDING IN LINGERIE",
        "decoy_subtitle": 'the tempting 4-tier <strong>"BEAUTY AND THE BEAST"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>BEAST, CANDELABRA, CLOCK, and TEACUP</em> immediately tempt a Disney fairy tale character grouping! "
            "However, each tile belongs to a completely different tier: "
            "<em>BEAST</em> is a Person Who Excels at Something (Yellow), "
            "<em>CLOCK</em> is Notice (Green), "
            "<em>TEACUP</em> is Descriptors for Small Animals (Blue), "
            "and <em>CANDELABRA</em> ends in Lingerie (Purple). "
            "Also beware of false miniature and toy dog-breed overlaps across categories!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that end with items of women's undergarments or lingerie: "
            "<em>CANDELABRA</em> (ends in 'bra'), <em>COWSLIP</em> (ends in 'slip'), "
            "<em>DIPHTHONG</em> (ends in 'thong'), and <em>STUTTGARTER</em> (ends in 'garter')."
        ),
    },
    "2026-11-19": {
        "trap_name": '5-word "SUBTERRANEAN PASSAGES" decoy trap',
        "purple_title": "START AND END WITH THE SAME THREE LETTERS",
        "decoy_subtitle": 'the tempting 5-word <strong>"SUBTERRANEAN EXCAVATION"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>UNDERGROUND, TUNNEL, BURROW, BORE, and DIG</em> tempt an immediate subterranean cluster! "
            "However, only four are verbs meaning to make a hole in the ground (Yellow: <em>BORE, BURROW, DIG, TUNNEL</em>). "
            "<em>UNDERGROUND</em> actually belongs to Purple for a clever letter-symmetry rule (starts and ends with 'UND'). "
            "Also beware of false drink-suffix decoys: <em>EINSTEIN</em> (stein), <em>HOTSHOT</em> (shot), and <em>UNDERGROUND</em> (round)!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that start and end with the exact same three letters: "
            "<em>EINSTEIN</em> (EIN...EIN), <em>GALANGAL</em> (GAL...GAL), <em>HOTSHOT</em> (HOT...HOT), and <em>UNDERGROUND</em> (UND...UND)."
        ),
    },
    "1257": {
        "trap_name": '5-word "SUBTERRANEAN PASSAGES" decoy trap',
        "purple_title": "START AND END WITH THE SAME THREE LETTERS",
        "decoy_subtitle": 'the tempting 5-word <strong>"SUBTERRANEAN EXCAVATION"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>UNDERGROUND, TUNNEL, BURROW, BORE, and DIG</em> tempt an immediate subterranean cluster! "
            "However, only four are verbs meaning to make a hole in the ground (Yellow: <em>BORE, BURROW, DIG, TUNNEL</em>). "
            "<em>UNDERGROUND</em> actually belongs to Purple for a clever letter-symmetry rule (starts and ends with 'UND'). "
            "Also beware of false drink-suffix decoys: <em>EINSTEIN</em> (stein), <em>HOTSHOT</em> (shot), and <em>UNDERGROUND</em> (round)!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that start and end with the exact same three letters: "
            "<em>EINSTEIN</em> (EIN...EIN), <em>GALANGAL</em> (GAL...GAL), <em>HOTSHOT</em> (HOT...HOT), and <em>UNDERGROUND</em> (UND...UND)."
        ),
    },
    "1373": {
        "trap_name": '5-word "SUBTERRANEAN PASSAGES" decoy trap',
        "purple_title": "START AND END WITH THE SAME THREE LETTERS",
        "decoy_subtitle": 'the tempting 5-word <strong>"SUBTERRANEAN EXCAVATION"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>UNDERGROUND, TUNNEL, BURROW, BORE, and DIG</em> tempt an immediate subterranean cluster! "
            "However, only four are verbs meaning to make a hole in the ground (Yellow: <em>BORE, BURROW, DIG, TUNNEL</em>). "
            "<em>UNDERGROUND</em> actually belongs to Purple for a clever letter-symmetry rule (starts and ends with 'UND'). "
            "Also beware of false drink-suffix decoys: <em>EINSTEIN</em> (stein), <em>HOTSHOT</em> (shot), and <em>UNDERGROUND</em> (round)!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that start and end with the exact same three letters: "
            "<em>EINSTEIN</em> (EIN...EIN), <em>GALANGAL</em> (GAL...GAL), <em>HOTSHOT</em> (HOT...HOT), and <em>UNDERGROUND</em> (UND...UND)."
        ),
    },
    "2026-11-18": {
        "trap_name": '4-tier "MUSTARD VARIETIES" decoy trap',
        "purple_title": "___ FRY",
        "decoy_subtitle": 'the seductive 4-tier <strong>"MUSTARD VARIETIES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>DIJON, HONEY, FRENCH, and YELLOW</em> tempt an immediate condiment selection! "
            "However, every single one belongs to a completely different color tier: "
            "<em>YELLOW</em> is a Lemon descriptor (Yellow), "
            "<em>HONEY</em> is produced by bees (Green), "
            "<em>DIJON</em> is a City in France (Blue), "
            "and <em>FRENCH</em> precedes Fry (Purple). "
            "Do not burn a guess grouping mustard varieties together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words and phrases that precede 'FRY': "
            "<em>DEEP</em> (deep fry), <em>FRENCH</em> (French fry), <em>SMALL</em> (small fry), and <em>VOCAL</em> (vocal fry)."
        ),
    },
    "1256": {
        "trap_name": '4-tier "MUSTARD VARIETIES" decoy trap',
        "purple_title": "___ FRY",
        "decoy_subtitle": 'the seductive 4-tier <strong>"MUSTARD VARIETIES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>DIJON, HONEY, FRENCH, and YELLOW</em> tempt an immediate condiment selection! "
            "However, every single one belongs to a completely different color tier: "
            "<em>YELLOW</em> is a Lemon descriptor (Yellow), "
            "<em>HONEY</em> is produced by bees (Green), "
            "<em>DIJON</em> is a City in France (Blue), "
            "and <em>FRENCH</em> precedes Fry (Purple). "
            "Do not burn a guess grouping mustard varieties together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words and phrases that precede 'FRY': "
            "<em>DEEP</em> (deep fry), <em>FRENCH</em> (French fry), <em>SMALL</em> (small fry), and <em>VOCAL</em> (vocal fry)."
        ),
    },
    "1375": {
        "trap_name": '4-tier "MUSTARD VARIETIES" decoy trap',
        "purple_title": "___ FRY",
        "decoy_subtitle": 'the seductive 4-tier <strong>"MUSTARD VARIETIES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>DIJON, HONEY, FRENCH, and YELLOW</em> tempt an immediate condiment selection! "
            "However, every single one belongs to a completely different color tier: "
            "<em>YELLOW</em> is a Lemon descriptor (Yellow), "
            "<em>HONEY</em> is produced by bees (Green), "
            "<em>DIJON</em> is a City in France (Blue), "
            "and <em>FRENCH</em> precedes Fry (Purple). "
            "Do not burn a guess grouping mustard varieties together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words and phrases that precede 'FRY': "
            "<em>DEEP</em> (deep fry), <em>FRENCH</em> (French fry), <em>SMALL</em> (small fry), and <em>VOCAL</em> (vocal fry)."
        ),
    },
    "2026-11-17": {
        "trap_name": '4-tier "BEATLES SONGS" decoy trap',
        "purple_title": "ENDING IN BOWLING TERMS",
        "decoy_subtitle": 'the seductive 4-tier <strong>"BEATLES SONGS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>COME TOGETHER, BLACKBIRD, HELP, and PENNY LANE</em> tempt an immediate iconic Beatles playlist! "
            "However, every single one belongs to a completely different color tier: "
            "<em>COME TOGETHER</em> means Convene (Yellow), "
            "<em>BLACKBIRD</em> is in the nursery rhyme Sixpence (Green), "
            "<em>HELP</em> is a Film with an exclamation mark (Blue), "
            "and <em>PENNY LANE</em> ends in a bowling term (Purple). "
            "Do not burn a guess grouping Beatles songs together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words and phrases that end in ten-pin bowling terms: "
            "<em>KINGPIN</em> (pin), <em>MASKED BALL</em> (ball), <em>PENNY LANE</em> (lane), and <em>VALLEY</em> (alley)."
        ),
    },
    "1255": {
        "trap_name": '4-tier "BEATLES SONGS" decoy trap',
        "purple_title": "ENDING IN BOWLING TERMS",
        "decoy_subtitle": 'the seductive 4-tier <strong>"BEATLES SONGS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>COME TOGETHER, BLACKBIRD, HELP, and PENNY LANE</em> tempt an immediate iconic Beatles playlist! "
            "However, every single one belongs to a completely different color tier: "
            "<em>COME TOGETHER</em> means Convene (Yellow), "
            "<em>BLACKBIRD</em> is in the nursery rhyme Sixpence (Green), "
            "<em>HELP</em> is a Film with an exclamation mark (Blue), "
            "and <em>PENNY LANE</em> ends in a bowling term (Purple). "
            "Do not burn a guess grouping Beatles songs together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words and phrases that end in ten-pin bowling terms: "
            "<em>KINGPIN</em> (pin), <em>MASKED BALL</em> (ball), <em>PENNY LANE</em> (lane), and <em>VALLEY</em> (alley)."
        ),
    },
    "1362": {
        "trap_name": '4-tier "BEATLES SONGS" decoy trap',
        "purple_title": "ENDING IN BOWLING TERMS",
        "decoy_subtitle": 'the seductive 4-tier <strong>"BEATLES SONGS"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>COME TOGETHER, BLACKBIRD, HELP, and PENNY LANE</em> tempt an immediate iconic Beatles playlist! "
            "However, every single one belongs to a completely different color tier: "
            "<em>COME TOGETHER</em> means Convene (Yellow), "
            "<em>BLACKBIRD</em> is in the nursery rhyme Sixpence (Green), "
            "<em>HELP</em> is a Film with an exclamation mark (Blue), "
            "and <em>PENNY LANE</em> ends in a bowling term (Purple). "
            "Do not burn a guess grouping Beatles songs together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words and phrases that end in ten-pin bowling terms: "
            "<em>KINGPIN</em> (pin), <em>MASKED BALL</em> (ball), <em>PENNY LANE</em> (lane), and <em>VALLEY</em> (alley)."
        ),
    },
    "2026-11-16": {
        "trap_name": 'sneaky "FOOD & GROCERY" decoy trap',
        "purple_title": "FALL ___",
        "decoy_subtitle": 'the sneaky <strong>"FOOD & GROCERY"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>CHICKEN, SAUSAGE, ONION, and MELON</em> tempt an immediate cooking and grocery list grouping! "
            "However, they cross three different seasonal categories: "
            "<em>SAUSAGE</em> follows Summer (Yellow), "
            "<em>CHICKEN</em> and <em>ONION</em> follow Spring (Green), "
            "and <em>MELON</em> follows Winter (Blue). "
            "Do not burn a guess grouping foods together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects phrases that follow 'FALL': "
            "<em>FALL ASLEEP</em>, <em>FALL FOLIAGE</em>, <em>FALL GUY</em>, and <em>FALL IN LOVE</em>."
        ),
    },
    "1254": {
        "trap_name": 'sneaky "FOOD & GROCERY" decoy trap',
        "purple_title": "FALL ___",
        "decoy_subtitle": 'the sneaky <strong>"FOOD & GROCERY"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>CHICKEN, SAUSAGE, ONION, and MELON</em> tempt an immediate cooking and grocery list grouping! "
            "However, they cross three different seasonal categories: "
            "<em>SAUSAGE</em> follows Summer (Yellow), "
            "<em>CHICKEN</em> and <em>ONION</em> follow Spring (Green), "
            "and <em>MELON</em> follows Winter (Blue). "
            "Do not burn a guess grouping foods together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects phrases that follow 'FALL': "
            "<em>FALL ASLEEP</em>, <em>FALL FOLIAGE</em>, <em>FALL GUY</em>, and <em>FALL IN LOVE</em>."
        ),
    },
    "1363": {
        "trap_name": 'sneaky "FOOD & GROCERY" decoy trap',
        "purple_title": "FALL ___",
        "decoy_subtitle": 'the sneaky <strong>"FOOD & GROCERY"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>CHICKEN, SAUSAGE, ONION, and MELON</em> tempt an immediate cooking and grocery list grouping! "
            "However, they cross three different seasonal categories: "
            "<em>SAUSAGE</em> follows Summer (Yellow), "
            "<em>CHICKEN</em> and <em>ONION</em> follow Spring (Green), "
            "and <em>MELON</em> follows Winter (Blue). "
            "Do not burn a guess grouping foods together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects phrases that follow 'FALL': "
            "<em>FALL ASLEEP</em>, <em>FALL FOLIAGE</em>, <em>FALL GUY</em>, and <em>FALL IN LOVE</em>."
        ),
    },
    "2026-11-15": {
        "trap_name": 'sneaky "RECORDS & ARCHIVES" decoy trap',
        "purple_title": "ENDING IN VEGETABLES IN THE ALLIUM FAMILY",
        "decoy_subtitle": 'the sneaky <strong>"RECORDS & ARCHIVES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>ARCHIVE, RECORD, HISTORIC, and REGISTRY</em> tempt an immediate documentation / official records grouping! "
            "However, they cross three different color tiers: "
            "<em>RECORD</em> and <em>HISTORIC</em> are things that are Unmatched (Yellow), "
            "<em>REGISTRY</em> is a Wedding Website section (Green), "
            "and <em>ARCHIVE</em> ends in an allium vegetable (chive) in the Purple tier. "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that end with vegetables in the allium family: "
            "<em>ARCHIVE</em> (chive), <em>OCTONION</em> (onion), <em>RAPSCALLION</em> (scallion), and <em>SLEEK</em> (leek)."
        ),
    },
    "1253": {
        "trap_name": 'sneaky "RECORDS & ARCHIVES" decoy trap',
        "purple_title": "ENDING IN VEGETABLES IN THE ALLIUM FAMILY",
        "decoy_subtitle": 'the sneaky <strong>"RECORDS & ARCHIVES"</strong> decoy trap',
        "red_herring_advisory": (
            "<em>ARCHIVE, RECORD, HISTORIC, and REGISTRY</em> tempt an immediate documentation / official records grouping! "
            "However, they cross three different color tiers: "
            "<em>RECORD</em> and <em>HISTORIC</em> are things that are Unmatched (Yellow), "
            "<em>REGISTRY</em> is a Wedding Website section (Green), "
            "and <em>ARCHIVE</em> ends in an allium vegetable (chive) in the Purple tier. "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects words that end with vegetables in the allium family: "
            "<em>ARCHIVE</em> (chive), <em>OCTONION</em> (onion), <em>RAPSCALLION</em> (scallion), and <em>SLEEK</em> (leek)."
        ),
    },
    "1360": {
        "trap_name": "3-tier WATER & OCEAN decoy or BRAIN ___ compounds",
        "purple_title": "BRAIN ___",
        "decoy_subtitle": "the 3-tier <strong>WATER & OCEAN</strong> decoy trap",
        "red_herring_advisory": (
            "<em>SURF, WAVES, WATER SKIER, and BARGE</em> tempt an immediate water/ocean grouping! "
            "However, every single one belongs to a completely different tier: "
            "<em>SURF</em> is an Internet action (Yellow), <em>WAVES</em> is a Brain compound (Purple), "
            "and <em>BARGE</em> and <em>WATER SKIER</em> are things that are towed (Blue). "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects compound words and idioms beginning with 'BRAIN': "
            "<em>BRAIN FREEZE</em>, <em>BRAIN TEASER</em>, <em>BRAIN TRUST</em>, and <em>BRAIN WAVES</em>."
        ),
    },
    "2026-11-13": {
        "trap_name": "3-tier WATER & OCEAN decoy or BRAIN ___ compounds",
        "purple_title": "BRAIN ___",
        "decoy_subtitle": "the 3-tier <strong>WATER & OCEAN</strong> decoy trap",
        "red_herring_advisory": (
            "<em>SURF, WAVES, WATER SKIER, and BARGE</em> tempt an immediate water/ocean grouping! "
            "However, every single one belongs to a completely different tier: "
            "<em>SURF</em> is an Internet action (Yellow), <em>WAVES</em> is a Brain compound (Purple), "
            "and <em>BARGE</em> and <em>WATER SKIER</em> are things that are towed (Blue). "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects compound words and idioms beginning with 'BRAIN': "
            "<em>BRAIN FREEZE</em>, <em>BRAIN TEASER</em>, <em>BRAIN TRUST</em>, and <em>BRAIN WAVES</em>."
        ),
    },
    "1351": {
        "trap_name": "5-word CUT decoy or vegetable homophones",
        "purple_title": "VEGETABLE HOMOPHONES",
        "decoy_subtitle": "the 5-word <strong>CUT</strong> salon decoy trap",
        "red_herring_advisory": (
            "<em>CUT</em> connects to both <strong>HAIR SALON SERVICES</strong> "
            "(with <em>TRIM, BLOWOUT, COLOR, EXTENSIONS</em>) and <strong>MUSCULAR</strong> "
            "(with <em>BUILT, JACKED, RIPPED</em>). Isolating the physical fitness tier immediately "
            "neutralizes the decoy trap."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on vegetable homophones: "
            "<em>CARAT</em> (carrot), <em>CHARRED</em> (chard), <em>KORN</em> (corn), and <em>LEAK</em> (leek)."
        ),
    },
    "2026-11-08": {
        "trap_name": "5-word CUT decoy or vegetable homophones",
        "purple_title": "VEGETABLE HOMOPHONES",
        "decoy_subtitle": "the 5-word <strong>CUT</strong> salon decoy trap",
        "red_herring_advisory": (
            "<em>CUT</em> connects to both <strong>HAIR SALON SERVICES</strong> "
            "(with <em>TRIM, BLOWOUT, COLOR, EXTENSIONS</em>) and <strong>MUSCULAR</strong> "
            "(with <em>BUILT, JACKED, RIPPED</em>). Isolating the physical fitness tier immediately "
            "neutralizes the decoy trap."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on vegetable homophones: "
            "<em>CARAT</em> (carrot), <em>CHARRED</em> (chard), <em>KORN</em> (corn), and <em>LEAK</em> (leek)."
        ),
    },
    "1350": {
        "trap_name": "cardinal directions decoy or storm endings",
        "purple_title": "ENDS OF STORM TYPES",
        "decoy_subtitle": "the cardinal directions decoy trap",
        "red_herring_advisory": (
            "<em>EASTER</em> appears alongside <em>NORTH</em> and <em>SOUTH</em>, creating an alluring "
            "compass direction trap. Isolating the storm endings neutralizes the decoy."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on storm endings: "
            "<em>CANE</em> (hurricane), <em>CLONE</em> (cyclone), <em>EASTER</em> (nor'easter), and <em>SOON</em> (monsoon)."
        ),
    },
    "2026-11-07": {
        "trap_name": "cardinal directions decoy or storm endings",
        "purple_title": "ENDS OF STORM TYPES",
        "decoy_subtitle": "the cardinal directions decoy trap",
        "red_herring_advisory": (
            "<em>EASTER</em> appears alongside <em>NORTH</em> and <em>SOUTH</em>, creating an alluring "
            "compass direction trap. Isolating the storm endings neutralizes the decoy."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on storm endings: "
            "<em>CANE</em> (hurricane), <em>CLONE</em> (cyclone), <em>EASTER</em> (nor'easter), and <em>SOON</em> (monsoon)."
        ),
    },
    "1366": {
        "trap_name": "CARD SHARK scam decoy or sea creature endings",
        "purple_title": "ENDING IN SEA CREATURES",
        "decoy_subtitle": "the 5-word <strong>CARD SHARK</strong> scam decoy trap",
        "red_herring_advisory": (
            "<em>CARD SHARK</em> appears alongside <em>CON JOB, SHELL GAME, FLIMFLAM, and RIP-OFF</em>, "
            "tempting an immediate deceitful scheme grouping. However, recognizing that <em>CARD SHARK</em> "
            "ends with a marine animal (shark) unlocks the Purple tier and leaves the four true swindles intact."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on compound terms ending in sea creatures: "
            "<em>CARD SHARK</em> (shark), <em>FUN SPONGE</em> (sponge), <em>GAMMA RAY</em> (ray), and <em>NAVY SEAL</em> (seal)."
        ),
    },
    "2026-11-09": {
        "trap_name": "CARD SHARK scam decoy or sea creature endings",
        "purple_title": "ENDING IN SEA CREATURES",
        "decoy_subtitle": "the 5-word <strong>CARD SHARK</strong> scam decoy trap",
        "red_herring_advisory": (
            "<em>CARD SHARK</em> appears alongside <em>CON JOB, SHELL GAME, FLIMFLAM, and RIP-OFF</em>, "
            "tempting an immediate deceitful scheme grouping. However, recognizing that <em>CARD SHARK</em> "
            "ends with a marine animal (shark) unlocks the Purple tier and leaves the four true swindles intact."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on compound terms ending in sea creatures: "
            "<em>CARD SHARK</em> (shark), <em>FUN SPONGE</em> (sponge), <em>GAMMA RAY</em> (ray), and <em>NAVY SEAL</em> (seal)."
        ),
    },
    "1361": {
        "trap_name": "BEEKEEPER trade decoy or five-vowel words",
        "purple_title": "WORDS WITH FIVE OF ONE VOWEL",
        "decoy_subtitle": "the 5-word <strong>BEEKEEPER</strong> trade decoy trap",
        "red_herring_advisory": (
            "<em>BEEKEEPER</em> appears alongside <em>APOTHECARY, HABERDASHER, SCRIVENER, and WAINWRIGHT</em>, "
            "tempting an immediate historical occupation grouping. However, recognizing that <em>BEEKEEPER</em> "
            "contains five E's unlocks the Purple vowel tier and leaves the four true old-timey trades intact."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on words containing five of a single vowel: "
            "<em>ABRACADABRA</em> (five A's), <em>BEEKEEPER</em> (five E's), <em>INVISIBILITY</em> (five I's), and <em>PROTOZOOLOGY</em> (five O's)."
        ),
    },
    "2026-11-10": {
        "trap_name": "BEEKEEPER trade decoy or five-vowel words",
        "purple_title": "WORDS WITH FIVE OF ONE VOWEL",
        "decoy_subtitle": "the 5-word <strong>BEEKEEPER</strong> trade decoy trap",
        "red_herring_advisory": (
            "<em>BEEKEEPER</em> appears alongside <em>APOTHECARY, HABERDASHER, SCRIVENER, and WAINWRIGHT</em>, "
            "tempting an immediate historical occupation grouping. However, recognizing that <em>BEEKEEPER</em> "
            "contains five E's unlocks the Purple vowel tier and leaves the four true old-timey trades intact."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on words containing five of a single vowel: "
            "<em>ABRACADABRA</em> (five A's), <em>BEEKEEPER</em> (five E's), <em>INVISIBILITY</em> (five I's), and <em>PROTOZOOLOGY</em> (five O's)."
        ),
    },
    "1249": {
        "trap_name": "rainbow TEA decoy or words ending in palindromes",
        "purple_title": "WORDS ENDING IN PALINDROMES",
        "decoy_subtitle": "the 4-color <strong>TEA</strong> rainbow decoy trap",
        "red_herring_advisory": (
            "<em>GREEN, AFTERNOON, BUBBLE, and HERBAL</em> tempt an immediate 'Types of Tea' grouping. "
            "However, recognizing that each belongs to a different tier (Golf, Palindromes, Inflatables, Medicine) "
            "dissolves the decoy and keeps all four groups clean."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on words ending in palindromes: "
            "<em>AFTERNOON</em> (noon), <em>PATOOT</em> (toot), <em>RHEOSTATS</em> (stats), and <em>SHREDDER</em> (redder)."
        ),
    },
    "1250": {
        "trap_name": "BACK TO THE FUTURE decoy or Oscar Best Picture winners",
        "purple_title": "STARTING WITH BEST PICTURE OSCAR WINNERS",
        "decoy_subtitle": "the 4-color <strong>BACK TO THE FUTURE</strong> rainbow decoy trap",
        "red_herring_advisory": (
            "<em>GREAT SCOTT, FLUX CAPACITOR, DOC BROWN, and MARTY MCFLY</em> immediately suggest a "
            "4-word sci-fi movie theme! However, every single one belongs to a completely different tier: "
            "<em>GREAT SCOTT</em> is an exclamation (Yellow), <em>FLUX CAPACITOR</em> starts with a variation (Green), "
            "<em>DOC BROWN</em> ends in a cooking method (Blue), and <em>MARTY MCFLY</em> starts with an Oscar winner (Purple). "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects phrases whose opening words won the Academy Award for Best Picture: "
            "<em>GLADIATOR</em> SANDALS (Gladiator, 2000), <em>MARTY</em> MCFLY (Marty, 1955), "
            "<em>MOONLIGHT</em> SONATA (Moonlight, 2016), and <em>ROCKY</em> ROAD (Rocky, 1976)."
        ),
    },
    "1352": {
        "trap_name": "BACK TO THE FUTURE decoy or Oscar Best Picture winners",
        "purple_title": "STARTING WITH BEST PICTURE OSCAR WINNERS",
        "decoy_subtitle": "the 4-color <strong>BACK TO THE FUTURE</strong> rainbow decoy trap",
        "red_herring_advisory": (
            "<em>GREAT SCOTT, FLUX CAPACITOR, DOC BROWN, and MARTY MCFLY</em> immediately suggest a "
            "4-word sci-fi movie theme! However, every single one belongs to a completely different tier: "
            "<em>GREAT SCOTT</em> is an exclamation (Yellow), <em>FLUX CAPACITOR</em> starts with a variation (Green), "
            "<em>DOC BROWN</em> ends in a cooking method (Blue), and <em>MARTY MCFLY</em> starts with an Oscar winner (Purple). "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects phrases whose opening words won the Academy Award for Best Picture: "
            "<em>GLADIATOR</em> SANDALS (Gladiator, 2000), <em>MARTY</em> MCFLY (Marty, 1955), "
            "<em>MOONLIGHT</em> SONATA (Moonlight, 2016), and <em>ROCKY</em> ROAD (Rocky, 1976)."
        ),
    },
    "2026-11-12": {
        "trap_name": "BACK TO THE FUTURE decoy or Oscar Best Picture winners",
        "purple_title": "STARTING WITH BEST PICTURE OSCAR WINNERS",
        "decoy_subtitle": "the 4-color <strong>BACK TO THE FUTURE</strong> rainbow decoy trap",
        "red_herring_advisory": (
            "<em>GREAT SCOTT, FLUX CAPACITOR, DOC BROWN, and MARTY MCFLY</em> immediately suggest a "
            "4-word sci-fi movie theme! However, every single one belongs to a completely different tier: "
            "<em>GREAT SCOTT</em> is an exclamation (Yellow), <em>FLUX CAPACITOR</em> starts with a variation (Green), "
            "<em>DOC BROWN</em> ends in a cooking method (Blue), and <em>MARTY MCFLY</em> starts with an Oscar winner (Purple). "
            "Do not burn a guess grouping them together!"
        ),
        "wordplay_breakdown": (
            "The Purple group connects phrases whose opening words won the Academy Award for Best Picture: "
            "<em>GLADIATOR</em> SANDALS (Gladiator, 2000), <em>MARTY</em> MCFLY (Marty, 1955), "
            "<em>MOONLIGHT</em> SONATA (Moonlight, 2016), and <em>ROCKY</em> ROAD (Rocky, 1976)."
        ),
    },
    "1354": {
        "trap_name": "rainbow TEA decoy or words ending in palindromes",
        "purple_title": "WORDS ENDING IN PALINDROMES",
        "decoy_subtitle": "the 4-color <strong>TEA</strong> rainbow decoy trap",
        "red_herring_advisory": (
            "<em>GREEN, AFTERNOON, BUBBLE, and HERBAL</em> tempt an immediate 'Types of Tea' grouping. "
            "However, recognizing that each belongs to a different tier (Golf, Palindromes, Inflatables, Medicine) "
            "dissolves the decoy and keeps all four groups clean."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on words ending in palindromes: "
            "<em>AFTERNOON</em> (noon), <em>PATOOT</em> (toot), <em>RHEOSTATS</em> (stats), and <em>SHREDDER</em> (redder)."
        ),
    },
    "2026-11-11": {
        "trap_name": "rainbow TEA decoy or words ending in palindromes",
        "purple_title": "WORDS ENDING IN PALINDROMES",
        "decoy_subtitle": "the 4-color <strong>TEA</strong> rainbow decoy trap",
        "red_herring_advisory": (
            "<em>GREEN, AFTERNOON, BUBBLE, and HERBAL</em> tempt an immediate 'Types of Tea' grouping. "
            "However, recognizing that each belongs to a different tier (Golf, Palindromes, Inflatables, Medicine) "
            "dissolves the decoy and keeps all four groups clean."
        ),
        "wordplay_breakdown": (
            "The Purple group relies on words ending in palindromes: "
            "<em>AFTERNOON</em> (noon), <em>PATOOT</em> (toot), <em>RHEOSTATS</em> (stats), and <em>SHREDDER</em> (redder)."
        ),
    },
}


def _merge_auto_staged_web_meta() -> None:
    meta_file = Path(__file__).resolve().parent / "curated_daily_metadata.json"
    if not meta_file.exists():
        return
    try:
        store = json.loads(meta_file.read_text(encoding="utf-8").lstrip("\ufeff"))
        for dt_key, rec in store.get("puzzles", {}).items():
            wm = rec.get("web_meta")
            if isinstance(wm, dict):
                CURATED_PUZZLE_METADATA.setdefault(dt_key, wm)
                if rec.get("puzzle_number") is not None:
                    CURATED_PUZZLE_METADATA.setdefault(str(rec["puzzle_number"]), wm)
    except Exception:
        pass


_merge_auto_staged_web_meta()


def load_daily_puzzle(puzzle_path: Path) -> Dict[str, Any]:
    """Load and validate daily_puzzle.json."""
    if not puzzle_path.exists():
        raise FileNotFoundError(
            f"daily_puzzle.json not found at '{puzzle_path}'. "
            "Run 'python fetch_daily_puzzle.py' first."
        )
    with open(puzzle_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "categories" not in data or len(data["categories"]) < 4:
        raise ValueError(f"Invalid puzzle format in {puzzle_path}: expected 4 categories.")
    return data


def parse_puzzle_date_info(puzzle_data: Dict[str, Any]) -> Dict[str, str]:
    """Extract day name, formatted date, and puzzle number."""
    date_str = str(puzzle_data.get("date", "2026-11-08"))
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        day_name = dt.strftime("%A")
        formatted_date = f"{dt.strftime('%b')} {dt.day}, {dt.year}"
    except ValueError:
        day_name = "Today"
        formatted_date = date_str

    puzzle_id = str(puzzle_data.get("id", ""))
    return {
        "date_str": date_str,
        "day_name": day_name,
        "formatted_date": formatted_date,
        "puzzle_id": puzzle_id,
    }


def extract_trap_metadata(puzzle_data: Dict[str, Any], custom_trap: Optional[str] = None) -> Dict[str, str]:
    """Extract or infer trap name, subtitle description, and purple category."""
    pid = str(puzzle_data.get("id", ""))
    pdate = str(puzzle_data.get("date", ""))

    curated = CURATED_PUZZLE_METADATA.get(pid) or CURATED_PUZZLE_METADATA.get(pdate)
    categories = puzzle_data.get("categories", [])
    purple_cat = next((c for c in categories if c.get("level") == 3), categories[-1] if categories else {})
    purple_title = purple_cat.get("title", "PURPLE WORDPLAY").strip().upper()
    purple_words = [str(w).upper() for w in purple_cat.get("words", [])]

    if curated and not custom_trap:
        return curated.copy()

    if custom_trap:
        trap_name = custom_trap.strip()
    else:
        # Heuristic: Check for compass / direction words
        all_words = [str(w).upper() for c in categories for w in c.get("words", [])]
        compass = [w for w in all_words if any(d in w for d in ["NORTH", "SOUTH", "EAST", "WEST"])]
        if len(compass) >= 3:
            trap_name = f"cardinal directions decoy or {purple_title.lower()}"
        else:
            cat0 = categories[0].get("title", "decoy").strip().lower() if categories else "decoy"
            trap_name = f"{cat0} decoy or {purple_title.lower()}"

    decoy_subtitle = f"the {trap_name}"
    red_herring_advisory = (
        "Watch out for candidate crossover between groups before committing guesses. "
        "Isolating straightforward tiers immediately neutralizes decoy traps."
    )
    wordplay_breakdown = (
        f"The Purple group relies on {purple_title.lower()}: "
        + ", ".join(f"<em>{w}</em>" for w in purple_words) + "."
    )

    return {
        "trap_name": trap_name,
        "purple_title": purple_title,
        "decoy_subtitle": decoy_subtitle,
        "red_herring_advisory": red_herring_advisory,
        "wordplay_breakdown": wordplay_breakdown,
    }


def extract_video_id(raw_id_or_url: str) -> str:
    """Extract clean 11-character video ID from a URL or raw ID string."""
    if not raw_id_or_url:
        return ""
    val = raw_id_or_url.strip()
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([a-zA-Z0-9_-]{11})", val)
    if m:
        return m.group(1)
    m = re.search(r"([a-zA-Z0-9_-]{11})", val)
    if m:
        return m.group(1)
    return val


def get_cached_short_id(root_dir: Path, fallback: str = "TF_eBP_eN20") -> str:
    """Retrieve saved short ID from file, existing HTML, or fallback."""
    id_file = root_dir / "output_shorts" / "latest_short_id.txt"
    if id_file.exists():
        stored = extract_video_id(id_file.read_text(encoding="utf-8").strip())
        if stored:
            return stored

    # Check existing breakdowns.html
    breakdowns_file = root_dir / "public" / "breakdowns.html"
    if breakdowns_file.exists():
        content = breakdowns_file.read_text(encoding="utf-8")
        m = re.search(r'youtube-nocookie\.com/embed/([a-zA-Z0-9_-]+)', content)
        if m:
            return extract_video_id(m.group(1))

    return fallback


def save_cached_short_id(root_dir: Path, short_id: str) -> None:
    """Save active Short ID for subsequent workflow steps."""
    clean_id = extract_video_id(short_id)
    out_dir = root_dir / "output_shorts"
    out_dir.mkdir(parents=True, exist_ok=True)
    id_file = out_dir / "latest_short_id.txt"
    id_file.write_text(clean_id, encoding="utf-8")


def get_cached_masterclass_id(root_dir: Path, fallback: str = "G50D-qZDsC4") -> str:
    """Retrieve saved Masterclass ID from file or fallback."""
    id_file = root_dir / "output_masterclass" / "latest_masterclass_id.txt"
    if id_file.exists():
        stored = extract_video_id(id_file.read_text(encoding="utf-8").strip())
        if stored:
            return stored
    return fallback


def save_cached_masterclass_id(root_dir: Path, masterclass_id: str) -> None:
    """Save active Masterclass ID for subsequent workflow steps."""
    clean_id = extract_video_id(masterclass_id)
    out_dir = root_dir / "output_masterclass"
    out_dir.mkdir(parents=True, exist_ok=True)
    id_file = out_dir / "latest_masterclass_id.txt"
    id_file.write_text(clean_id, encoding="utf-8")


def generate_chapters_html(categories: List[Dict[str, Any]], trap_meta: Dict[str, str]) -> Tuple[str, str]:
    """Generate dynamic video chapter items for both Short and Masterclass modes."""
    cats_by_level = {c.get("level", i): c.get("title", f"Tier {i+1}").strip().title() for i, c in enumerate(categories)}
    y_title = cats_by_level.get(0, "Direct Synonyms")
    g_title = cats_by_level.get(1, "Media Attention")
    b_title = cats_by_level.get(2, "Things That Are Towed")
    p_title = cats_by_level.get(3, "Lateral Wordplay")

    clean_decoy = re.sub(r'<[^>]+>', '', trap_meta.get("decoy_subtitle", "Decoy Trap")).strip()
    if clean_decoy.lower().startswith("the "):
        clean_decoy = clean_decoy[4:]
    clean_decoy = clean_decoy.title()

    short_chapters = f'''<div class="chapters-list" id="chapters-list-short">
                                    <div class="chapter-item" onclick="seekVideo(0)">
                                        <span class="chapter-time">0:00</span>
                                        <span class="chapter-desc">{clean_decoy} Alert</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(18)">
                                        <span class="chapter-time">0:18</span>
                                        <span class="chapter-desc">Lateral Wordplay &amp; {p_title} Clue</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(35)">
                                        <span class="chapter-time">0:35</span>
                                        <span class="chapter-desc">Safe Solve Strategy &bull; Streak Protected!</span>
                                    </div>
                                </div>'''

    masterclass_chapters = f'''<div class="chapters-list" id="chapters-list-masterclass" style="display: none;">
                                    <div class="chapter-item" onclick="seekVideo(0)">
                                        <span class="chapter-time">0:00</span>
                                        <span class="chapter-desc">Introduction &amp; Decoy Trap Alert</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(35)">
                                        <span class="chapter-time">0:35</span>
                                        <span class="chapter-desc">🟨 {y_title}</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(133)">
                                        <span class="chapter-time">2:13</span>
                                        <span class="chapter-desc">🟩 {g_title}</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(225)">
                                        <span class="chapter-time">3:45</span>
                                        <span class="chapter-desc">🟦 {b_title}</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(316)">
                                        <span class="chapter-time">5:16</span>
                                        <span class="chapter-desc">🟪 {p_title} Wordplay</span>
                                    </div>
                                    <div class="chapter-item" onclick="seekVideo(399)">
                                        <span class="chapter-time">6:39</span>
                                        <span class="chapter-desc">Complete Solved Grid Recap</span>
                                    </div>
                                </div>'''
    return short_chapters, masterclass_chapters


def sync_announcement_banners(
    root_dir: Path,
    trap_name: str,
    day_name: str,
    dry_run: bool = False,
) -> Dict[Path, bool]:
    """
    Update announcement banner copy across public HTML pages.
    Format: Stuck on today's {trap_name}? Watch {day_name}'s breakdown →
    Anchor: breakdowns.html#today
    """
    banner_text = f"Stuck on today's {trap_name}? Watch {day_name}'s breakdown &rarr;"
    results: Dict[Path, bool] = {}

    ribbon_pattern = re.compile(
        r'(<aside\s+class="breakdown-teaser-ribbon"[^>]*>.*?'
        r'<span\s+style="[^"]*font-weight:\s*700[^"]*">\s*)'
        r'.*?'
        r'(\s*</span>\s*</div>\s*<a\s+href=")[^"]*(".*?</aside>)',
        re.DOTALL,
    )

    for rel_path in BANNER_PAGES:
        file_path = root_dir / rel_path
        if not file_path.exists():
            print(f"    [!] Warning: File {rel_path} does not exist.")
            results[file_path] = False
            continue

        original_content = file_path.read_text(encoding="utf-8")
        if not ribbon_pattern.search(original_content):
            print(f"    [!] Warning: .breakdown-teaser-ribbon not found in {rel_path}.")
            results[file_path] = False
            continue

        updated_content = ribbon_pattern.sub(
            rf'\g<1>{banner_text}\g<2>breakdowns.html#today\g<3>',
            original_content,
        )

        has_changed = (updated_content != original_content)
        results[file_path] = has_changed

        if has_changed:
            if not dry_run:
                file_path.write_text(updated_content, encoding="utf-8")
                print(f"    [✓] Updated banner in {rel_path}")
            else:
                print(f"    [~] [DRY-RUN] Would update banner in {rel_path}")
        else:
            print(f"    [-] Banner already up-to-date in {rel_path}")

    return results


def generate_solved_stack_html(categories: List[Dict[str, Any]]) -> str:
    """Generate 4 color tier rows with category labels directly over rows of 4 tiles."""
    tier_meta = {
        0: ("yellow", "pill-yellow", "tile-yellow", "🟨 YELLOW TIER", "Direct Match"),
        1: ("green",  "pill-green",  "tile-green",  "🟩 GREEN TIER",  "Theme &amp; Context"),
        2: ("blue",   "pill-blue",   "tile-blue",   "🟦 BLUE TIER",   "Compounds &amp; Trivia"),
        3: ("purple", "pill-purple", "tile-purple", "🟪 PURPLE TIER", "Lateral Wordplay"),
    }
    sorted_cats = sorted(categories, key=lambda c: c.get("level", 0))
    stack_rows: List[str] = []
    for cat in sorted_cats:
        lvl = cat.get("level", 0)
        tier_color, pill_cls, tile_cls, badge_label, hint_label = tier_meta.get(
            lvl, ("yellow", "pill-yellow", "tile-yellow", "🟨 YELLOW TIER", "Direct Match")
        )
        title = cat.get("title", "").strip().upper()
        words = cat.get("words", [])
        tiles_html = "\n".join(
            f'                                <div class="solved-tile {tile_cls}">{w.strip().upper()}</div>'
            for w in words
        )
        stack_rows.append(f"""                            <div class="solved-tier-row tier-{tier_color}">
                                <div class="solved-tier-header">
                                    <div class="tier-header-left">
                                        <span class="tier-pill {pill_cls}">{badge_label}</span>
                                        <span class="tier-title">{title}</span>
                                    </div>
                                    <span class="tier-hint-sub">{hint_label}</span>
                                </div>
                                <div class="solved-row-tiles">
{tiles_html}
                                </div>
                            </div>""")
    return '<!-- Solved Board in 4-Word Rows with Labels Over Them -->\n                        <div class="solved-tiers-stack" id="solved-tiers-stack">\n' + "\n".join(stack_rows) + '\n                        </div>'


def generate_board_tiles_html(categories: List[Dict[str, Any]]) -> str:
    """Generate 16 colored word tiles sorted by tier level."""
    tier_classes = {0: "tile-yellow", 1: "tile-green", 2: "tile-blue", 3: "tile-purple"}
    sorted_cats = sorted(categories, key=lambda c: c.get("level", 0))
    tiles: List[str] = []
    for cat in sorted_cats:
        level = cat.get("level", 0)
        cls = tier_classes.get(level, "tile-yellow")
        for word in cat.get("words", []):
            tiles.append(f'                            <div class="breakdown-tile {cls}">{word.upper()}</div>')
    return "\n".join(tiles)


def generate_legend_chips_html(categories: List[Dict[str, Any]]) -> str:
    """Generate 4 tier legend chips sorted by tier level."""
    sorted_cats = sorted(categories, key=lambda c: c.get("level", 0))
    emojis = {0: "🟨", 1: "🟩", 2: "🟦", 3: "🟪"}
    chip_classes = {0: "chip-yellow", 1: "chip-green", 2: "chip-blue", 3: "chip-purple"}
    chips: List[str] = []
    for cat in sorted_cats:
        lvl = cat.get("level", 0)
        emoji = emojis.get(lvl, "🟨")
        cls = chip_classes.get(lvl, "chip-yellow")
        title = cat.get("title", "").strip().title()
        chips.append(f'                            <span class="legend-chip {cls}">{emoji} {title}</span>')
    return "\n".join(chips)


def sync_breakdowns_page(
    root_dir: Path,
    puzzle_data: Dict[str, Any],
    short_id: Optional[str] = None,
    masterclass_id: Optional[str] = None,
    custom_subtitle: Optional[str] = None,
    dry_run: bool = False,
) -> Tuple[Path, bool]:
    """
    Programmatically update the #today spotlight container in public/breakdowns.html:
    1. Header: {day_name}, {formatted_date} • Puzzle #{puzzle_number}
    2. Subtitle: Describing revealed Purple wordplay and overlapping decoy trap
    3. YouTube iframe embed target set to latest Short ID
    4. 16 Board Tiles and Legend Chips
    """
    breakdowns_file = root_dir / "public" / "breakdowns.html"
    if not breakdowns_file.exists():
        raise FileNotFoundError(f"breakdowns.html not found at '{breakdowns_file}'")

    date_info = parse_puzzle_date_info(puzzle_data)
    trap_meta = extract_trap_metadata(puzzle_data)

    if not short_id:
        short_id = get_cached_short_id(root_dir)
    else:
        short_id = extract_video_id(short_id)
        if not dry_run:
            save_cached_short_id(root_dir, short_id)

    if not masterclass_id:
        masterclass_id = get_cached_masterclass_id(root_dir)
    else:
        masterclass_id = extract_video_id(masterclass_id)
        if not dry_run:
            save_cached_masterclass_id(root_dir, masterclass_id)

    date_str = date_info["date_str"]
    day_name = date_info["day_name"]
    formatted_date = date_info["formatted_date"]
    puzzle_id = date_info["puzzle_id"]

    badge_text = f"TODAY'S BREAKDOWN ({date_str})"
    header_text = f"{day_name}, {formatted_date} &bull; Puzzle #{puzzle_id}"

    purple_title = trap_meta["purple_title"]
    decoy_subtitle = trap_meta["decoy_subtitle"]
    if custom_subtitle:
        subtitle_html = f'<p style="font-size: 14px; color: var(--ink-muted); margin: 0;">{custom_subtitle}</p>'
    else:
        # Avoid duplicate "the"
        prefix = "" if decoy_subtitle.lower().startswith("the ") else "the "
        subtitle_html = (
            f'<p style="font-size: 14px; color: var(--ink-muted); margin: 0;">'
            f'Step-by-step breakdown of the <strong>{purple_title}</strong> wordplay &amp; {prefix}{decoy_subtitle}.</p>'
        )

    iframe_title = f"NYT Connections Hints Today - {day_name} {formatted_date}"
    iframe_html = (
        f'<div class="short-container">\n'
        f'                            <iframe src="https://www.youtube-nocookie.com/embed/{short_id}?rel=0" '
        f'title="{iframe_title}" '
        f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>\n'
        f'                        </div>'
    )

    original_html = breakdowns_file.read_text(encoding="utf-8")

    section_pattern = re.compile(r'(<section class="daily-spotlight" id="today">)(.*?)(</section>)', re.DOTALL)
    m = section_pattern.search(original_html)
    if not m:
        raise ValueError("Could not find <section class='daily-spotlight' id='today'> in breakdowns.html")

    pre, body, post = m.group(1), m.group(2), m.group(3)

    # 1. Update Badge
    body = re.sub(r'<span class="badge-today">.*?</span>', f'<span class="badge-today">{badge_text}</span>', body)

    # 2. Update Header
    body = re.sub(
        r'<h2 style="margin: 8px 0 4px 0; font-size: 22px;">.*?</h2>',
        f'<h2 style="margin: 8px 0 4px 0; font-size: 22px;">{header_text}</h2>',
        body,
    )

    # 3. Update Subtitle
    body = re.sub(
        r'<p style="font-size: 14px; color: var\(--ink-muted\); margin: 0;">.*?</p>',
        subtitle_html,
        body,
        flags=re.DOTALL,
    )

    # 4. Update Video Bento / Iframe
    if 'id="video-bento"' in body:
        # Update facade thumbnail
        body = re.sub(
            r'(id="facade-thumb"\s+src=")https://i\.ytimg\.com/vi/[a-zA-Z0-9_-]+/hqdefault\.jpg(")',
            rf'\g<1>https://i.ytimg.com/vi/{short_id}/hqdefault.jpg\g<2>',
            body,
        )
        # Update chapters dynamically
        short_chapters, masterclass_chapters = generate_chapters_html(
            puzzle_data.get("categories", []),
            trap_meta,
        )
        chapters_box_html = (
            f'<div class="video-chapters-box" id="video-chapters-box">\n'
            f'                                <div class="chapters-header">\n'
            f'                                    <span class="chapters-title">⏱️ VIDEO TIMESTAMPS</span>\n'
            f'                                    <span class="chapters-safe-pill">Spoiler-Free Cues</span>\n'
            f'                                </div>\n'
            f'                                {short_chapters}\n'
            f'                                {masterclass_chapters}\n'
            f'                            </div>'
        )
        body = re.sub(
            r'<div class="video-chapters-box" id="video-chapters-box">.*?(?=\s*<!-- Friendly Coach Tip Bar -->)',
            chapters_box_html,
            body,
            flags=re.DOTALL,
        )
    elif '<div class="short-container">' in body:
        body = re.sub(
            r'<div class="short-container">\s*<iframe .*?</iframe>\s*</div>',
            iframe_html,
            body,
            flags=re.DOTALL,
        )

    # 5. Update Advisory Box
    advisory_html = (
        f'<div class="trap-advisory-box">\n'
        f'                            <strong>⚠️ Red Herring Advisory:</strong> {trap_meta["red_herring_advisory"]}\n'
        f'                        </div>'
    )
    body = re.sub(
        r'<div class="trap-advisory-box">.*?</div>',
        advisory_html,
        body,
        flags=re.DOTALL,
    )

    # 6. Update Solved Board (Rows of 4 with labels over them)
    solved_stack_html = generate_solved_stack_html(puzzle_data.get("categories", []))
    if 'id="solved-tiers-stack"' in body or 'class="solved-tiers-stack"' in body:
        body = re.sub(
            r'(?:<!-- Solved Board in 4-Word Rows with Labels Over Them -->\s*)?<div class="solved-tiers-stack"[^>]*>.*?(?=\s*<p style="font-size: 13px; color: var\(--ink-muted\); margin: 12px 0 0 0;)',
            f"{solved_stack_html}\n\n                        ",
            body,
            flags=re.DOTALL,
        )
    else:
        # Fallback / Upgrade from legacy breakdown-grid & tier-legend-row
        body = re.sub(
            r'<div class="breakdown-grid"[^>]*>.*?(?:<div class="tier-legend-row">.*?</div>\s*)?(?=\s*<p style="font-size: 13px; color: var\(--ink-muted\); margin: 12px 0 0 0;)',
            f'{solved_stack_html}\n\n                        ',
            body,
            flags=re.DOTALL,
        )

    # 8. Update Wordplay Breakdown
    wordplay_html = (
        f'<p style="font-size: 13px; color: var(--ink-muted); margin: 12px 0 0 0; line-height: 1.5;">\n'
        f'                            <strong>Lateral Wordplay Breakdown:</strong> {trap_meta["wordplay_breakdown"]}\n'
        f'                        </p>'
    )
    body = re.sub(
        r'<p style="font-size: 13px; color: var\(--ink-muted\); margin: 12px 0 0 0; line-height: 1.5;">\s*<strong>Lateral Wordplay Breakdown:</strong>.*?</p>',
        wordplay_html,
        body,
        flags=re.DOTALL,
    )

    # 9. Update Word Guide (Lexical Encyclopedia Accordion)
    try:
        from lexical_sync import update_lexical_accordion_in_html
        body = update_lexical_accordion_in_html(body, puzzle_data, root_dir)
        print("    [✓] Synced 16-word lexical encyclopedia accordion.")
    except Exception as e:
        print(f"    [!] Warning: Failed to sync lexical accordion: {e}")

    updated_html = original_html[:m.start()] + pre + body + post + original_html[m.end():]
    
    # Also update short and masterclass in script VIDEO_CONFIG if present
    updated_html = re.sub(
        r'(short:\s*{\s*id:\s*")[a-zA-Z0-9_-]+(")',
        rf'\g<1>{short_id}\g<2>',
        updated_html,
    )
    updated_html = re.sub(
        r'(short:\s*{\s*id:\s*"[^"]*",\s*title:\s*")[^"]*(")',
        rf'\g<1>NYT Connections Hints Today - {day_name} {formatted_date}\g<2>',
        updated_html,
    )
    if masterclass_id:
        updated_html = re.sub(
            r'(masterclass:\s*{\s*id:\s*")[a-zA-Z0-9_-]+(")',
            rf'\g<1>{masterclass_id}\g<2>',
            updated_html,
        )
        updated_html = re.sub(
            r'(masterclass:\s*{\s*id:\s*"[^"]*",\s*title:\s*")[^"]*(")',
            rf'\g<1>Todays NYT Connections Explained ({formatted_date}) | Full Solution & Word Meanings (#{puzzle_id})\g<2>',
            updated_html,
        )
    
    has_changed = (updated_html != original_html)

    if has_changed:
        if not dry_run:
            breakdowns_file.write_text(updated_html, encoding="utf-8")
            print(f"    [✓] Updated #today spotlight in {breakdowns_file.name}")
        else:
            print(f"    [~] [DRY-RUN] Would update #today spotlight in {breakdowns_file.name}")
    else:
        print(f"    [-] #today spotlight already up-to-date in {breakdowns_file.name}")

    return breakdowns_file, has_changed


def sync_index_daily_words(
    root_dir: Path,
    puzzle_data: Dict[str, Any],
    dry_run: bool = False,
) -> Tuple[Path, bool]:
    """
    Synchronize public/daily_puzzle.json and public/index.html with today's 16 words:
    1. Writes public/daily_puzzle.json with formatted JSON.
    2. Updates public/index.html:
       - Header: {day_name}, {formatted_date} • Puzzle #{puzzle_id}
       - 16 scrambled starting board word chips
       - Embedded JavaScript `currentTodayPuzzle` object
    """
    date_info = parse_puzzle_date_info(puzzle_data)
    day_name = date_info["day_name"]
    formatted_date = date_info["formatted_date"]
    puzzle_id = date_info["puzzle_id"]
    date_str = date_info["date_str"]

    starting_board = puzzle_data.get("starting_board", [])
    if not starting_board or len(starting_board) != 16:
        starting_board = [w.upper() for c in puzzle_data.get("categories", []) for w in c.get("words", [])]

    # 1. Update public/daily_puzzle.json
    pub_json_file = root_dir / "public" / "daily_puzzle.json"
    if not dry_run:
        pub_json_file.write_text(json.dumps(puzzle_data, indent=2), encoding="utf-8")
        print(f"    [✓] Synced {pub_json_file.name} for {date_str} (Puzzle #{puzzle_id})")
    else:
        print(f"    [~] [DRY-RUN] Would sync {pub_json_file.name} for {date_str}")

    # 2. Update public/scratchboard.html and public/index.html
    scratch_file = root_dir / "public" / "scratchboard.html"
    if scratch_file.exists():
        orig_scratch = scratch_file.read_text(encoding="utf-8")
        updated_scratch = orig_scratch

        header_text = f"{day_name}, {formatted_date} &bull; Puzzle #{puzzle_id}"
        updated_scratch = re.sub(
            r'<h2 class="today-title-text" id="todayTitleText">.*?</h2>',
            f'<h2 class="today-title-text" id="todayTitleText">{header_text}</h2>',
            updated_scratch
        )

        chips_html = "\n".join(f'                    <div class="today-word-chip">{w.upper()}</div>' for w in starting_board)
        chips_container = f'<div class="today-chips-container" id="todayChipsContainer">\n{chips_html}\n                </div>'
        updated_scratch = re.sub(
            r'<div class="today-chips-container" id="todayChipsContainer">.*?</div>\s*(?=\s*<!-- Deck Actions -->)',
            chips_container + '\n',
            updated_scratch,
            flags=re.DOTALL
        )

        js_puzzle_str = json.dumps(puzzle_data, indent=4)
        js_replacement = f'let currentTodayPuzzle = {js_puzzle_str};'
        updated_scratch = re.sub(
            r'let currentTodayPuzzle\s*=\s*\{.*?\};\s*(?=\s*// Render Word Chips Dynamically)',
            js_replacement + '\n\n        ',
            updated_scratch,
            flags=re.DOTALL
        )

        if updated_scratch != orig_scratch:
            if not dry_run:
                scratch_file.write_text(updated_scratch, encoding="utf-8")
                print(f"    [✓] Synced today's 16 words in {scratch_file.name}")
            else:
                print(f"    [~] [DRY-RUN] Would update today's words in {scratch_file.name}")
        else:
            print(f"    [-] Today's words in {scratch_file.name} already up-to-date")

    index_file = root_dir / "public" / "index.html"
    try:
        from generate_new_index import generate_index_html
        if not dry_run:
            generate_index_html(puzzle_file=root_dir / "daily_puzzle.json", output_file=index_file)
            print(f"    [✓] Synced {index_file.name} with today's thematic nudges and clues")
    except Exception as e:
        print(f"    [!] Warning: Failed to regenerate index.html ({e})")
    return index_file, False


def archive_previous_breakdown(root_dir: Path, current_date: str, dry_run: bool = False) -> Optional[Path]:
    """
    If breakdowns.html currently contains a spotlight for a previous day,
    snapshot that day's breakdown into public/breakdowns/YYYY-MM-DD.html
    and ensure it is linked in the archive list and sitemap.xml.
    """
    breakdowns_file = root_dir / "public" / "breakdowns.html"
    if not breakdowns_file.exists():
        return None

    content = breakdowns_file.read_text(encoding="utf-8")
    m = re.search(r'<span class="badge-today">TODAY\'S BREAKDOWN \((.*?)\)</span>', content)
    if not m:
        return None

    prev_date = m.group(1).strip()
    if prev_date == current_date:
        return None  # Already today

    archive_dir = root_dir / "public" / "breakdowns"
    archive_dir.mkdir(parents=True, exist_ok=True)
    archive_file = archive_dir / f"{prev_date}.html"

    if archive_file.exists():
        print(f"    [-] Archive {archive_file.name} already exists.")
        return archive_file

    print(f"    [+] Archiving previous breakdown ({prev_date}) -> {archive_file.name}...")

    section_m = re.search(r'(<section class="daily-spotlight" id="today">.*?</section>)', content, re.DOTALL)
    if not section_m:
        return None

    spotlight_html = section_m.group(1)
    spotlight_html = re.sub(
        r'<span class="badge-today">TODAY\'S BREAKDOWN \(.*?\)</span>',
        f'<span class="badge-archive">PAST PUZZLE • {prev_date}</span>',
        spotlight_html
    )
    spotlight_html = re.sub(r'<span class="live-pill">.*?</span>', '', spotlight_html)
    spotlight_html = spotlight_html.replace('id="today"', '')

    standalone_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-ERDGNDJ01Q"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', 'G-ERDGNDJ01Q');
    </script>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="robots" content="noindex, follow">
    <meta name="description" content="Complete puzzle hints, board walkthrough, and 16-word guide for NYT Connections ({prev_date}).">
    <link rel="canonical" href="https://connectionsassistant.com/breakdowns/{prev_date}.html">
    <title>NYT Connections Hints & Breakdown — {prev_date} | Connections Assistant</title>
    <link rel="stylesheet" href="../style.css">
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,600&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
</head>
<body>
    <div class="container" style="max-width: 960px; margin: 0 auto; padding: 24px 16px;">
        <header style="margin-bottom: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
                <h1 style="font-family: 'Fraunces', serif; font-size: 24px; margin: 0;">
                    <a href="../index.html" style="text-decoration: none; color: inherit;">Connections Grouping Assistant</a>
                </h1>
                <nav style="display: flex; gap: 8px;">
                    <a href="../breakdowns.html" class="btn-tactile btn-primary" style="font-size: 12px; padding: 6px 12px; text-decoration: none;">Today's Board &rarr;</a>
                </nav>
            </div>
        </header>
        <div style="margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px;">
            <a href="../breakdowns.html" style="font-family: 'JetBrains Mono', monospace; font-size: 13px; font-weight: 700; text-decoration: none; color: var(--ink);">&larr; Back to Today's Live Breakdown</a>
            <span style="font-size: 12px; color: var(--ink-muted);">Past Puzzle Breakdown</span>
        </div>
        <main>
            {spotlight_html}
        </main>
    </div>
</body>
</html>"""

    if not dry_run:
        archive_file.write_text(standalone_html, encoding="utf-8")
        print(f"    [✓] Created evergreen archive: {archive_file.name}")

        sitemap_file = root_dir / "public" / "sitemap.xml"
        if sitemap_file.exists():
            sm = sitemap_file.read_text(encoding="utf-8")
            target_url = f"https://connectionsassistant.com/breakdowns/{prev_date}.html"
            if target_url not in sm:
                entry = f"""  <url>
    <loc>{target_url}</loc>
    <lastmod>{prev_date}</lastmod>
    <changefreq>never</changefreq>
    <priority>0.80</priority>
  </url>
</urlset>"""
                sm = sm.replace("</urlset>", entry)
                sitemap_file.write_text(sm, encoding="utf-8")
                print(f"    [✓] Added {target_url} to sitemap.xml")

    return archive_file


def deploy_hosting(root_dir: Path) -> bool:
    """Deploy public/ directory to Firebase Hosting."""
    print("[+] Initiating Firebase Hosting deployment (`firebase deploy --only hosting`)...")
    cmd = "firebase deploy --only hosting"
    result = subprocess.run(cmd, cwd=root_dir, shell=True, text=True, capture_output=True)
    if result.returncode == 0:
        print("[✓] Firebase Hosting deployment successful!")
        for line in result.stdout.splitlines():
            if "Hosting URL" in line or "Deploy complete" in line:
                print(f"    {line.strip()}")
        return True
    else:
        print(f"[!] Firebase Hosting deployment failed with code {result.returncode}:", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        return False


def sync_web_pipeline(
    root_dir: Optional[Path] = None,
    puzzle_path: Optional[Path] = None,
    short_id: Optional[str] = None,
    masterclass_id: Optional[str] = None,
    trap_name: Optional[str] = None,
    deploy: bool = False,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """
    Main programmatic pipeline coordinating banner synchronization,
    breakdowns.html staging, and optional hosting deployment.
    """
    if root_dir is None:
        root_dir = Path(__file__).resolve().parent

    if puzzle_path is None:
        puzzle_path = root_dir / "daily_puzzle.json"

    print(f"[+] Loading puzzle data from {puzzle_path.name}...")
    puzzle_data = load_daily_puzzle(puzzle_path)
    date_info = parse_puzzle_date_info(puzzle_data)
    trap_meta = extract_trap_metadata(puzzle_data, custom_trap=trap_name)

    effective_trap_name = trap_meta["trap_name"]
    day_name = date_info["day_name"]
    formatted_date = date_info["formatted_date"]
    puzzle_id = date_info["puzzle_id"]

    if not short_id:
        short_id = get_cached_short_id(root_dir)
    else:
        short_id = extract_video_id(short_id)

    if not masterclass_id:
        masterclass_id = get_cached_masterclass_id(root_dir)
    else:
        masterclass_id = extract_video_id(masterclass_id)

    print(f"    - Date: {date_info['date_str']} ({day_name}, {formatted_date})")
    print(f"    - Puzzle #{puzzle_id}")
    print(f"    - Decoy Trap Name: '{effective_trap_name}'")
    print(f"    - Purple Category: '{trap_meta['purple_title']}'")
    print(f"    - YouTube Short ID: '{short_id}'")
    print(f"    - YouTube Masterclass ID: '{masterclass_id}'")

    print("\n[+] Step 1: Synchronizing multi-page announcement banners...")
    banner_results = sync_announcement_banners(
        root_dir=root_dir,
        trap_name=effective_trap_name,
        day_name=day_name,
        dry_run=dry_run,
    )

    print("\n[+] Step 2a: Archiving previous day's breakdown if rolling over...")
    archive_file = archive_previous_breakdown(
        root_dir=root_dir,
        current_date=date_info["date_str"],
        dry_run=dry_run,
    )

    print("\n[+] Step 2b: Staging public/breakdowns.html (#today container)...")
    breakdowns_file, breakdowns_changed = sync_breakdowns_page(
        root_dir=root_dir,
        puzzle_data=puzzle_data,
        short_id=short_id,
        masterclass_id=masterclass_id,
        dry_run=dry_run,
    )

    print("\n[+] Step 2c: Updating 30-day historical archives, navigation links, and sitemap...")
    try:
        cache_dir = root_dir / "puzzle_history_cache"
        cache_dir.mkdir(parents=True, exist_ok=True)
        today_cache = cache_dir / f"{date_info['date_str']}.json"
        if not today_cache.exists():
            today_cache.write_text(json.dumps(puzzle_data, indent=2), encoding="utf-8")
            print(f"    [✓] Cached today's puzzle #{puzzle_id} ({date_info['date_str']}) in puzzle_history_cache/")
        import subprocess
        subprocess.run([sys.executable, str(root_dir / "run_generate_all_archives.py")], check=True)
        print("    [✓] 30-day archive & history updated successfully.")
    except Exception as e:
        print(f"    [!] Warning: Failed to refresh archive directory ({e})")

    print("\n[+] Step 2d: Synchronizing today's 16 words on index.html and public/daily_puzzle.json...")
    index_file, index_changed = sync_index_daily_words(
        root_dir=root_dir,
        puzzle_data=puzzle_data,
        dry_run=dry_run,
    )

    print("\n[+] Step 2e: Enforcing Phase 3 SEO & Metadata compliance...")
    audit_script = root_dir / "audit_phase3_readiness.py"
    if audit_script.exists():
        audit_res = subprocess.run([sys.executable, str(audit_script)], capture_output=True, text=True)
        if audit_res.returncode != 0:
            print(f"[!] ERROR: Phase 3 Compliance Audit FAILED:\n{audit_res.stdout}\n{audit_res.stderr}")
            if deploy and not dry_run:
                raise RuntimeError("Deployment halted: Phase 3 compliance checks did not pass 100%.")
        else:
            print("    [✓] Phase 3 compliance checks PASSED 100% (CHK-001 through CHK-007 verified).")

    deploy_success = False
    if deploy:
        if dry_run:
            print("\n[~] [DRY-RUN] Deployment skipped due to --dry-run.")
        else:
            print("\n[+] Step 3: Deploying hosting to production...")
            deploy_success = deploy_hosting(root_dir)

    return {
        "puzzle_id": puzzle_id,
        "date_info": date_info,
        "trap_meta": trap_meta,
        "short_id": short_id,
        "masterclass_id": masterclass_id,
        "banner_results": banner_results,
        "breakdowns_changed": breakdowns_changed,
        "index_changed": index_changed,
        "deployed": deploy_success,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Automated multi-page banner sync and breakdowns.html staging pipeline."
    )
    parser.add_argument(
        "--puzzle",
        default=None,
        help="Path to daily_puzzle.json (defaults to project root)",
    )
    parser.add_argument(
        "--short-id",
        default=None,
        help="YouTube Short ID to embed in breakdowns.html (e.g. TF_eBP_eN20)",
    )
    parser.add_argument(
        "--masterclass-id",
        default=None,
        help="YouTube Masterclass Video ID to embed in breakdowns.html (e.g. G50D-qZDsC4)",
    )
    parser.add_argument(
        "--trap-name",
        default=None,
        help="Custom primary decoy trap name for announcement banners",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview changes without modifying files or deploying",
    )
    parser.add_argument(
        "--deploy",
        action="store_true",
        help="Deploy public/ to Firebase Hosting after updating files",
    )

    args = parser.parse_args()
    root_dir = Path(__file__).resolve().parent
    puzzle_path = Path(args.puzzle).resolve() if args.puzzle else None

    try:
        sync_web_pipeline(
            root_dir=root_dir,
            puzzle_path=puzzle_path,
            short_id=args.short_id,
            masterclass_id=args.masterclass_id,
            trap_name=args.trap_name,
            deploy=args.deploy,
            dry_run=args.dry_run,
        )
    except Exception as e:
        print(f"[!] Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
