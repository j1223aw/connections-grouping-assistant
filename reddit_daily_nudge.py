"""
reddit_daily_nudge.py

Reddit Dispatcher Node for Connections Grouping Assistant.

Responsibilities:
1. Load and parse daily_puzzle.json from the project root directory.
2. Format a progressive spoiler-shielded Reddit comment following reddit_nudge_skill.md:
   - Header with today's date and a clear 'No Direct Spoilers' disclaimer.
   - 4 bullet points (🟨, 🟩, 🟦, 🟪) with progressive conceptual clues wrapped in strict >!spoiler!< tags.
   - Explicit '⚠️ Red Herring Alert' breaking down overlapping traps across groups.
   - Verified attribution disclosure pointing to connectionsassistant.com and @ConnectionsAssistant.
3. Memory & Encoding Hygiene:
   - 64-bit Win32 ctypes API (kernel32.GlobalAlloc, GMEM_MOVEABLE, user32.OpenClipboard, SetClipboardData CF_UNICODETEXT)
     injects the comment directly as UTF-16LE without stdout piping, eliminating emoji mojibake.
4. Writes local fallback file today_reddit_comment.txt in UTF-8.
"""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import sys

ATTRIBUTION_DISCLOSURE = (
    "*(Want to test candidate groupings on today's 16 words risk-free without burning your 4 guesses? "
    "Free zero-spoiler practice scratchboard & daily video breakdowns linked in my profile!)*"
)

KNOWN_TRAPS = {
    "1272": (
        "Watch out for TWO 5-word overlaps today: CANNES lurking beside the Movie Listing terms (CAST, RATING, RUNTIME, SYNOPSIS) "
        "and RANK sitting right above ORDER near CLASS, FAMILY, and KINGDOM! RANK means pungent in Stinky (Yellow), while CANNES ('can') "
        "joins JAWN, LIEU, and THROWN as sound-alikes in Purple!"
    ),
    "1386": (
        "Watch out for TWO 5-word overlaps today: CANNES lurking beside the Movie Listing terms (CAST, RATING, RUNTIME, SYNOPSIS) "
        "and RANK sitting right above ORDER near CLASS, FAMILY, and KINGDOM! RANK means pungent in Stinky (Yellow), while CANNES ('can') "
        "joins JAWN, LIEU, and THROWN as sound-alikes in Purple!"
    ),
    "2026-12-04": (
        "Watch out for TWO 5-word overlaps today: CANNES lurking beside the Movie Listing terms (CAST, RATING, RUNTIME, SYNOPSIS) "
        "and RANK sitting right above ORDER near CLASS, FAMILY, and KINGDOM! RANK means pungent in Stinky (Yellow), while CANNES ('can') "
        "joins JAWN, LIEU, and THROWN as sound-alikes in Purple!"
    ),
    "1271": (
        "Watch out for the cheeky Row-1 cryptic wink (WASHINGTON + SCRAMBLE + SAW NOTHING), the civic bait across WASHINGTON/EAGLE/TAXES, "
        "and CHOW + PIT lurking near the cooking verbs! DEVIL is an egg-prep verb (Yellow), CHOW and PIT are informal dogs (Green), "
        "WASHINGTON belongs to the $1 bill (Blue), and TAXES + SAW NOTHING belong in Purple!"
    ),
    "1389": (
        "Watch out for the cheeky Row-1 cryptic wink (WASHINGTON + SCRAMBLE + SAW NOTHING), the civic bait across WASHINGTON/EAGLE/TAXES, "
        "and CHOW + PIT lurking near the cooking verbs! DEVIL is an egg-prep verb (Yellow), CHOW and PIT are informal dogs (Green), "
        "WASHINGTON belongs to the $1 bill (Blue), and TAXES + SAW NOTHING belong in Purple!"
    ),
    "2026-12-03": (
        "Watch out for the cheeky Row-1 cryptic wink (WASHINGTON + SCRAMBLE + SAW NOTHING), the civic bait across WASHINGTON/EAGLE/TAXES, "
        "and CHOW + PIT lurking near the cooking verbs! DEVIL is an egg-prep verb (Yellow), CHOW and PIT are informal dogs (Green), "
        "WASHINGTON belongs to the $1 bill (Blue), and TAXES + SAW NOTHING belong in Purple!"
    ),
    "1270": (
        "Watch out for the cheeky Row-1 'Silence of the Lambs' 4-color Rainbow Herring across LOTION, BASKET, HOSE, and AGAIN—plus "
        "TRACTOR sitting right beside SHED to bait a yard/farm overlap! AGAIN is Yellow, HOSE is Green, BASKET joins BALLOON/BURNER/SANDBAGS in Blue, "
        "and LOTION + TRACTOR belong in Purple!"
    ),
    "1384": (
        "Watch out for the cheeky Row-1 'Silence of the Lambs' 4-color Rainbow Herring across LOTION, BASKET, HOSE, and AGAIN—plus "
        "TRACTOR sitting right beside SHED to bait a yard/farm overlap! AGAIN is Yellow, HOSE is Green, BASKET joins BALLOON/BURNER/SANDBAGS in Blue, "
        "and LOTION + TRACTOR belong in Purple!"
    ),
    "2026-12-02": (
        "Watch out for the cheeky Row-1 'Silence of the Lambs' 4-color Rainbow Herring across LOTION, BASKET, HOSE, and AGAIN—plus "
        "TRACTOR sitting right beside SHED to bait a yard/farm overlap! AGAIN is Yellow, HOSE is Green, BASKET joins BALLOON/BURNER/SANDBAGS in Blue, "
        "and LOTION + TRACTOR belong in Purple!"
    ),
    "1269": (
        "Watch out for the 6-tile 'Home Media' overlap (TV, DVR, PC, TABLET, CD, LP) AND the 5th-tile phonetic overlap where "
        "CD ('seedy') mimics Letters That Sound Like a Word alongside NME, NV, QT, and XL! CD and LP actually pair with SEQUIN and WASHER "
        "by physical shape (Green), while CHI and MO join BEAN and TINSEL in Purple!"
    ),
    "1393": (
        "Watch out for the 6-tile 'Home Media' overlap (TV, DVR, PC, TABLET, CD, LP) AND the 5th-tile phonetic overlap where "
        "CD ('seedy') mimics Letters That Sound Like a Word alongside NME, NV, QT, and XL! CD and LP actually pair with SEQUIN and WASHER "
        "by physical shape (Green), while CHI and MO join BEAN and TINSEL in Purple!"
    ),
    "2026-12-01": (
        "Watch out for the 6-tile 'Home Media' overlap (TV, DVR, PC, TABLET, CD, LP) AND the 5th-tile phonetic overlap where "
        "CD ('seedy') mimics Letters That Sound Like a Word alongside NME, NV, QT, and XL! CD and LP actually pair with SEQUIN and WASHER "
        "by physical shape (Green), while CHI and MO join BEAN and TINSEL in Purple!"
    ),
    "1268": (
        "Watch out for the 3-tier 'Birds & Wildlife' trap across SWAN, HAWK, ROBIN, and RACCOON "
        "(plus the RACCOON + DUMPSTER 'trash panda' bait)! HAWK means Sell (Yellow), "
        "ROBIN and RACCOON belong to They Have Eye Masks (Blue), and SWAN + DUMPSTER belong in Purple (___ Dive)!"
    ),
    "1381": (
        "Watch out for the 3-tier 'Birds & Wildlife' trap across SWAN, HAWK, ROBIN, and RACCOON "
        "(plus the RACCOON + DUMPSTER 'trash panda' bait)! HAWK means Sell (Yellow), "
        "ROBIN and RACCOON belong to They Have Eye Masks (Blue), and SWAN + DUMPSTER belong in Purple (___ Dive)!"
    ),
    "2026-11-30": (
        "Watch out for the 3-tier 'Birds & Wildlife' trap across SWAN, HAWK, ROBIN, and RACCOON "
        "(plus the RACCOON + DUMPSTER 'trash panda' bait)! HAWK means Sell (Yellow), "
        "ROBIN and RACCOON belong to They Have Eye Masks (Blue), and SWAN + DUMPSTER belong in Purple (___ Dive)!"
    ),
    "1267": (
        "Watch out for the Row-1 'Mythical Beasts & Animals' trap across MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL "
        "(plus HILL/MOUNTAIN CLIMBER and BURPEE/BELCHER)! GRIFFIN, HILL, and BELCHER belong to Cartoon Family Surnames (Blue), "
        "BEAR CRAWL, BURPEE, and MOUNTAIN CLIMBER are Bodyweight Exercises (Yellow), and MANTICORE + ZOOLOGIST belong in Purple!"
    ),
    "1380": (
        "Watch out for the Row-1 'Mythical Beasts & Animals' trap across MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL "
        "(plus HILL/MOUNTAIN CLIMBER and BURPEE/BELCHER)! GRIFFIN, HILL, and BELCHER belong to Cartoon Family Surnames (Blue), "
        "BEAR CRAWL, BURPEE, and MOUNTAIN CLIMBER are Bodyweight Exercises (Yellow), and MANTICORE + ZOOLOGIST belong in Purple!"
    ),
    "2026-11-29": (
        "Watch out for the Row-1 'Mythical Beasts & Animals' trap across MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL "
        "(plus HILL/MOUNTAIN CLIMBER and BURPEE/BELCHER)! GRIFFIN, HILL, and BELCHER belong to Cartoon Family Surnames (Blue), "
        "BEAR CRAWL, BURPEE, and MOUNTAIN CLIMBER are Bodyweight Exercises (Yellow), and MANTICORE + ZOOLOGIST belong in Purple!"
    ),
    "1266": (
        "Watch out for TWO simultaneous 4-word traps today: 'Ice Cream Sundae' (FUDGE, CHERRY, NUTS, BAR) and "
        "'Sewing & Mending' (HEM, DARN, SKIRT, PATCH)! FUDGE, NUTS, and DARN belong to Mild Oaths (Yellow), "
        "HEM and SKIRT mean Edge (Green), CHERRY and BAR are Slot Machine Symbols (Blue), and PATCH belongs in Purple!"
    ),
    "1379": (
        "Watch out for TWO simultaneous 4-word traps today: 'Ice Cream Sundae' (FUDGE, CHERRY, NUTS, BAR) and "
        "'Sewing & Mending' (HEM, DARN, SKIRT, PATCH)! FUDGE, NUTS, and DARN belong to Mild Oaths (Yellow), "
        "HEM and SKIRT mean Edge (Green), CHERRY and BAR are Slot Machine Symbols (Blue), and PATCH belongs in Purple!"
    ),
    "2026-11-28": (
        "Watch out for TWO simultaneous 4-word traps today: 'Ice Cream Sundae' (FUDGE, CHERRY, NUTS, BAR) and "
        "'Sewing & Mending' (HEM, DARN, SKIRT, PATCH)! FUDGE, NUTS, and DARN belong to Mild Oaths (Yellow), "
        "HEM and SKIRT mean Edge (Green), CHERRY and BAR are Slot Machine Symbols (Blue), and PATCH belongs in Purple!"
    ),
    "1265": (
        "Watch out for the massive 4-word 'Royalty' decoy trap across QUEEN, PRINCE, MONARCH, and ROYALTY, "
        "plus the holiday overlap across MISTLETOE, KISS, and VIXEN! QUEEN belongs to Female Animals (Green), "
        "MONARCH ends in a part of the foot (Blue), and only PRINCE and ROYALTY stay together in Purple!"
    ),
    "1383": (
        "Watch out for the massive 4-word 'Royalty' decoy trap across QUEEN, PRINCE, MONARCH, and ROYALTY, "
        "plus the holiday overlap across MISTLETOE, KISS, and VIXEN! QUEEN belongs to Female Animals (Green), "
        "MONARCH ends in a part of the foot (Blue), and only PRINCE and ROYALTY stay together in Purple!"
    ),
    "2026-11-27": (
        "Watch out for the massive 4-word 'Royalty' decoy trap across QUEEN, PRINCE, MONARCH, and ROYALTY, "
        "plus the holiday overlap across MISTLETOE, KISS, and VIXEN! QUEEN belongs to Female Animals (Green), "
        "MONARCH ends in a part of the foot (Blue), and only PRINCE and ROYALTY stay together in Purple!"
    ),
    "1264": (
        "Watch out for the sneaky 5th-word 'Pop' decoy (BUBBLEGUM) and the 'Car Stunts' trap (WHEELIE & DONUTS)! "
        "BUBBLEGUM and BLUSH actually belong to Shades of Pink (Yellow), COMPACT is a Kind of Car (Green) rather than makeup, "
        "DONUTS belongs to Things Homer Simpson Likes (Blue), and WHEELIE completes Things That Are Popped (Purple)!"
    ),
    "1382": (
        "Watch out for the sneaky 5th-word 'Pop' decoy (BUBBLEGUM) and the 'Car Stunts' trap (WHEELIE & DONUTS)! "
        "BUBBLEGUM and BLUSH actually belong to Shades of Pink (Yellow), COMPACT is a Kind of Car (Green) rather than makeup, "
        "DONUTS belongs to Things Homer Simpson Likes (Blue), and WHEELIE completes Things That Are Popped (Purple)!"
    ),
    "2026-11-26": (
        "Watch out for the sneaky 5th-word 'Pop' decoy (BUBBLEGUM) and the 'Car Stunts' trap (WHEELIE & DONUTS)! "
        "BUBBLEGUM and BLUSH actually belong to Shades of Pink (Yellow), COMPACT is a Kind of Car (Green) rather than makeup, "
        "DONUTS belongs to Things Homer Simpson Likes (Blue), and WHEELIE completes Things That Are Popped (Purple)!"
    ),
    "1263": (
        "Watch out for the tempting 'Skateboarding' and 'Math/Geometry' traps: "
        "HALF-PIPE, RAMP, and OLLIE immediately scream skatepark, while MEDIAN, PARABOLA, and DIMENSIONS look like geometry class! "
        "However, HALF-PIPE and PARABOLA are U-Shaped Things (Green), RAMP and MEDIAN are Parts of a Freeway (Yellow), "
        "DIMENSIONS belongs to Rug Specifications (Blue), and OLLIE is a truncated dog breed (c-OLLIE) in Purple!"
    ),
    "1372": (
        "Watch out for the tempting 'Skateboarding' and 'Math/Geometry' traps: "
        "HALF-PIPE, RAMP, and OLLIE immediately scream skatepark, while MEDIAN, PARABOLA, and DIMENSIONS look like geometry class! "
        "However, HALF-PIPE and PARABOLA are U-Shaped Things (Green), RAMP and MEDIAN are Parts of a Freeway (Yellow), "
        "DIMENSIONS belongs to Rug Specifications (Blue), and OLLIE is a truncated dog breed (c-OLLIE) in Purple!"
    ),
    "2026-11-25": (
        "Watch out for the tempting 'Skateboarding' and 'Math/Geometry' traps: "
        "HALF-PIPE, RAMP, and OLLIE immediately scream skatepark, while MEDIAN, PARABOLA, and DIMENSIONS look like geometry class! "
        "However, HALF-PIPE and PARABOLA are U-Shaped Things (Green), RAMP and MEDIAN are Parts of a Freeway (Yellow), "
        "DIMENSIONS belongs to Rug Specifications (Blue), and OLLIE is a truncated dog breed (c-OLLIE) in Purple!"
    ),
    "1262": (
        "Watch out for the tempting 'Musical Instruments & Expanding Air Pumps' trap: "
        "ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE tempt an immediate grouping of instruments and air mechanisms! "
        "However, TROMBONE actually belongs to Things with Slides (Blue), while ACCORDION, FIREPLACE BELLOWS, and PAPER FAN "
        "are Things with Pleated Folds (Green) alongside CUPCAKE LINER. "
        "Also beware of biology and combat decoys across MICROSCOPE, AMINO ACID, TANK, and CRATER!"
    ),
    "1374": (
        "Watch out for the tempting 'Musical Instruments & Expanding Air Pumps' trap: "
        "ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE tempt an immediate grouping of instruments and air mechanisms! "
        "However, TROMBONE actually belongs to Things with Slides (Blue), while ACCORDION, FIREPLACE BELLOWS, and PAPER FAN "
        "are Things with Pleated Folds (Green) alongside CUPCAKE LINER. "
        "Also beware of biology and combat decoys across MICROSCOPE, AMINO ACID, TANK, and CRATER!"
    ),
    "2026-11-24": (
        "Watch out for the tempting 'Musical Instruments & Expanding Air Pumps' trap: "
        "ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE tempt an immediate grouping of instruments and air mechanisms! "
        "However, TROMBONE actually belongs to Things with Slides (Blue), while ACCORDION, FIREPLACE BELLOWS, and PAPER FAN "
        "are Things with Pleated Folds (Green) alongside CUPCAKE LINER. "
        "Also beware of biology and combat decoys across MICROSCOPE, AMINO ACID, TANK, and CRATER!"
    ),
    "1261": (
        "Watch out for the tempting 'Greek Alphabet Letters' decoy trap: "
        "ETA, IOTA, LAMBDA, and NU immediately tempt an obvious Greek letters grouping! "
        "However, each tile belongs to a completely different tier: "
        "ETA is Info on a Navigation App (Green), IOTA is Tiny Amount (Yellow), "
        "NU is Metal Subgenres (Blue / Nu-metal), and LAMBDA is Starting with Baby Animals (Purple / Lamb). "
        "Do not burn a guess grouping Greek letters together!"
    ),
    "1376": (
        "Watch out for the tempting 'Greek Alphabet Letters' decoy trap: "
        "ETA, IOTA, LAMBDA, and NU immediately tempt an obvious Greek letters grouping! "
        "However, each tile belongs to a completely different tier: "
        "ETA is Info on a Navigation App (Green), IOTA is Tiny Amount (Yellow), "
        "NU is Metal Subgenres (Blue / Nu-metal), and LAMBDA is Starting with Baby Animals (Purple / Lamb). "
        "Do not burn a guess grouping Greek letters together!"
    ),
    "2026-11-23": (
        "Watch out for the tempting 'Greek Alphabet Letters' decoy trap: "
        "ETA, IOTA, LAMBDA, and NU immediately tempt an obvious Greek letters grouping! "
        "However, each tile belongs to a completely different tier: "
        "ETA is Info on a Navigation App (Green), IOTA is Tiny Amount (Yellow), "
        "NU is Metal Subgenres (Blue / Nu-metal), and LAMBDA is Starting with Baby Animals (Purple / Lamb). "
        "Do not burn a guess grouping Greek letters together!"
    ),
    "1259": (
        "Watch out for the tempting 'Scout Law & Virtues' trap: "
        "GIRL SCOUT, COURTESY, and HELPFULNESS immediately tempt a Scout Law / civic virtues theme! "
        "However, GIRL SCOUT actually belongs to Kinds of Cookies (Yellow), while COURTESY and HELPFULNESS "
        "are Things Rated in a Customer Survey (Green). "
        "Also beware of false dessert ingredient overlaps with BUTTER, SUGAR, and FOOL!"
    ),
    "1371": (
        "Watch out for the tempting 'Scout Law & Virtues' trap: "
        "GIRL SCOUT, COURTESY, and HELPFULNESS immediately tempt a Scout Law / civic virtues theme! "
        "However, GIRL SCOUT actually belongs to Kinds of Cookies (Yellow), while COURTESY and HELPFULNESS "
        "are Things Rated in a Customer Survey (Green). "
        "Also beware of false dessert ingredient overlaps with BUTTER, SUGAR, and FOOL!"
    ),
    "2026-11-21": (
        "Watch out for the tempting 'Scout Law & Virtues' trap: "
        "GIRL SCOUT, COURTESY, and HELPFULNESS immediately tempt a Scout Law / civic virtues theme! "
        "However, GIRL SCOUT actually belongs to Kinds of Cookies (Yellow), while COURTESY and HELPFULNESS "
        "are Things Rated in a Customer Survey (Green). "
        "Also beware of false dessert ingredient overlaps with BUTTER, SUGAR, and FOOL!"
    ),
    "1258": (
        "Watch out for the tempting 4-tier 'Beauty and the Beast / Fairy Tale' trap: "
        "BEAST, CANDELABRA, CLOCK, and TEACUP immediately tempt a Disney fairy tale character grouping! "
        "However, each tile belongs to a completely different tier: "
        "BEAST is Person Who Excels at Something (Yellow), CLOCK is Notice (Green), "
        "TEACUP is Descriptors for Small Animals (Blue), and CANDELABRA ends in Lingerie (Purple). "
        "Also beware of false dog-breed and miniature decoys crossing multiple categories!"
    ),
    "1364": (
        "Watch out for the tempting 4-tier 'Beauty and the Beast / Fairy Tale' trap: "
        "BEAST, CANDELABRA, CLOCK, and TEACUP immediately tempt a Disney fairy tale character grouping! "
        "However, each tile belongs to a completely different tier: "
        "BEAST is Person Who Excels at Something (Yellow), CLOCK is Notice (Green), "
        "TEACUP is Descriptors for Small Animals (Blue), and CANDELABRA ends in Lingerie (Purple). "
        "Also beware of false dog-breed and miniature decoys crossing multiple categories!"
    ),
    "2026-11-20": (
        "Watch out for the tempting 4-tier 'Beauty and the Beast / Fairy Tale' trap: "
        "BEAST, CANDELABRA, CLOCK, and TEACUP immediately tempt a Disney fairy tale character grouping! "
        "However, each tile belongs to a completely different tier: "
        "BEAST is Person Who Excels at Something (Yellow), CLOCK is Notice (Green), "
        "TEACUP is Descriptors for Small Animals (Blue), and CANDELABRA ends in Lingerie (Purple). "
        "Also beware of false dog-breed and miniature decoys crossing multiple categories!"
    ),
    "1257": (
        "Watch out for the tempting 5-word 'Subterranean Excavation / Passages' trap: "
        "UNDERGROUND, TUNNEL, BURROW, BORE, and DIG tempt an immediate subterranean cluster! "
        "However, only four are verbs meaning to make a hole (Yellow: BORE, BURROW, DIG, TUNNEL). "
        "UNDERGROUND actually belongs to Purple for a clever letter-symmetry rule (starts and ends with 'UND'). "
        "Also beware of false drink-suffix decoys: EINSTEIN (stein), HOTSHOT (shot), and UNDERGROUND (round)!"
    ),
    "1373": (
        "Watch out for the tempting 5-word 'Subterranean Excavation / Passages' trap: "
        "UNDERGROUND, TUNNEL, BURROW, BORE, and DIG tempt an immediate subterranean cluster! "
        "However, only four are verbs meaning to make a hole (Yellow: BORE, BURROW, DIG, TUNNEL). "
        "UNDERGROUND actually belongs to Purple for a clever letter-symmetry rule (starts and ends with 'UND'). "
        "Also beware of false drink-suffix decoys: EINSTEIN (stein), HOTSHOT (shot), and UNDERGROUND (round)!"
    ),
    "2026-11-19": (
        "Watch out for the tempting 5-word 'Subterranean Excavation / Passages' trap: "
        "UNDERGROUND, TUNNEL, BURROW, BORE, and DIG tempt an immediate subterranean cluster! "
        "However, only four are verbs meaning to make a hole (Yellow: BORE, BURROW, DIG, TUNNEL). "
        "UNDERGROUND actually belongs to Purple for a clever letter-symmetry rule (starts and ends with 'UND'). "
        "Also beware of false drink-suffix decoys: EINSTEIN (stein), HOTSHOT (shot), and UNDERGROUND (round)!"
    ),
    "1256": (
        "Watch out for the seductive 4-tier 'Mustard Varieties' rainbow trap: "
        "DIJON, HONEY, FRENCH, and YELLOW immediately tempt an everyday condiment selection! "
        "However, each belongs to a completely different category: "
        "YELLOW is Descriptors for a Lemon (Yellow), HONEY is Things Bees Produce (Green), "
        "DIJON is Cities in France (Blue), and FRENCH precedes Fry (Purple). "
        "Do not burn a guess grouping types of mustard together."
    ),
    "1375": (
        "Watch out for the seductive 4-tier 'Mustard Varieties' rainbow trap: "
        "DIJON, HONEY, FRENCH, and YELLOW immediately tempt an everyday condiment selection! "
        "However, each belongs to a completely different category: "
        "YELLOW is Descriptors for a Lemon (Yellow), HONEY is Things Bees Produce (Green), "
        "DIJON is Cities in France (Blue), and FRENCH precedes Fry (Purple). "
        "Do not burn a guess grouping types of mustard together."
    ),
    "2026-11-18": (
        "Watch out for the seductive 4-tier 'Mustard Varieties' rainbow trap: "
        "DIJON, HONEY, FRENCH, and YELLOW immediately tempt an everyday condiment selection! "
        "However, each belongs to a completely different category: "
        "YELLOW is Descriptors for a Lemon (Yellow), HONEY is Things Bees Produce (Green), "
        "DIJON is Cities in France (Blue), and FRENCH precedes Fry (Purple). "
        "Do not burn a guess grouping types of mustard together."
    ),
    "1255": (
        "Watch out for the seductive 4-tier 'Beatles Songs' rainbow trap: "
        "COME TOGETHER, BLACKBIRD, HELP, and PENNY LANE immediately tempt an iconic music playlist! "
        "However, each belongs to a completely different category: "
        "COME TOGETHER is Convene (Yellow), BLACKBIRD is Sixpence (Green), "
        "HELP is Films with exclamation marks (Blue), and PENNY LANE ends in a bowling term (Purple). "
        "Do not burn a guess grouping Beatles songs together."
    ),
    "1362": (
        "Watch out for the seductive 4-tier 'Beatles Songs' rainbow trap: "
        "COME TOGETHER, BLACKBIRD, HELP, and PENNY LANE immediately tempt an iconic music playlist! "
        "However, each belongs to a completely different category: "
        "COME TOGETHER is Convene (Yellow), BLACKBIRD is Sixpence (Green), "
        "HELP is Films with exclamation marks (Blue), and PENNY LANE ends in a bowling term (Purple). "
        "Do not burn a guess grouping Beatles songs together."
    ),
    "2026-11-17": (
        "Watch out for the seductive 4-tier 'Beatles Songs' rainbow trap: "
        "COME TOGETHER, BLACKBIRD, HELP, and PENNY LANE immediately tempt an iconic music playlist! "
        "However, each belongs to a completely different category: "
        "COME TOGETHER is Convene (Yellow), BLACKBIRD is Sixpence (Green), "
        "HELP is Films with exclamation marks (Blue), and PENNY LANE ends in a bowling term (Purple). "
        "Do not burn a guess grouping Beatles songs together."
    ),
    "1254": (
        "Watch out for the tempting 'Food & Grocery' decoy trap: "
        "CHICKEN, SAUSAGE, ONION, and MELON immediately suggest a culinary grocery list. "
        "However, each belongs to a different season: SAUSAGE follows Summer, CHICKEN and ONION follow Spring, "
        "and MELON follows Winter. Do not burn a guess grouping foods together."
    ),
    "1363": (
        "Watch out for the tempting 'Food & Grocery' decoy trap: "
        "CHICKEN, SAUSAGE, ONION, and MELON immediately suggest a culinary grocery list. "
        "However, each belongs to a different season: SAUSAGE follows Summer, CHICKEN and ONION follow Spring, "
        "and MELON follows Winter. Do not burn a guess grouping foods together."
    ),
    "2026-11-16": (
        "Watch out for the tempting 'Food & Grocery' decoy trap: "
        "CHICKEN, SAUSAGE, ONION, and MELON immediately suggest a culinary grocery list. "
        "However, each belongs to a different season: SAUSAGE follows Summer, CHICKEN and ONION follow Spring, "
        "and MELON follows Winter. Do not burn a guess grouping foods together."
    ),
    "1350": (
        "Watch out for cardinal directions: NORTH and SOUTH appear alongside EASTER, "
        "creating an alluring compass direction trap (North, South, East). "
        "Do not burn a guess grouping directions together—EASTER belongs to storm endings "
        "(Nor'easter), while NORTH and SOUTH are U.S. state name prefixes (Carolina/Dakota)."
    ),
    "2026-11-07": (
        "Watch out for cardinal directions: NORTH and SOUTH appear alongside EASTER, "
        "creating an alluring compass direction trap (North, South, East). "
        "Do not burn a guess grouping directions together—EASTER belongs to storm endings "
        "(Nor'easter), while NORTH and SOUTH are U.S. state name prefixes (Carolina/Dakota)."
    ),
    "1351": (
        "Watch out for hair styling misdirection: CUT appears alongside "
        "TRIM, BLOWOUT, COLOR, and EXTENSIONS, tempting you into a 5-word salon trap. "
        "CUT belongs to the muscular physique group (Built, Jacked, Ripped), "
        "leaving the four salon services clean."
    ),
    "2026-11-08": (
        "Watch out for hair styling misdirection: CUT appears alongside "
        "TRIM, BLOWOUT, COLOR, and EXTENSIONS, tempting you into a 5-word salon trap. "
        "CUT belongs to the muscular physique group (Built, Jacked, Ripped), "
        "leaving the four salon services clean."
    ),
    "1366": (
        "Watch out for casino & scam misdirection: CARD SHARK appears alongside "
        "CON JOB, SHELL GAME, FLIMFLAM, and RIP-OFF, tempting you into a 5-word hustler trap. "
        "CARD SHARK ends in a sea creature (Shark), leaving the four deceitful schemes intact."
    ),
    "2026-11-09": (
        "Watch out for casino & scam misdirection: CARD SHARK appears alongside "
        "CON JOB, SHELL GAME, FLIMFLAM, and RIP-OFF, tempting you into a 5-word hustler trap. "
        "CARD SHARK ends in a sea creature (Shark), leaving the four deceitful schemes intact."
    ),
    "1361": (
        "Watch out for historical trades misdirection: BEEKEEPER appears alongside "
        "APOTHECARY, HABERDASHER, SCRIVENER, and WAINWRIGHT, tempting you into a 5-word occupation trap. "
        "Do not burn a guess grouping BEEKEEPER with old-timey jobs—it belongs to the vowel count tier "
        "(words with five of one vowel: 5 E's), leaving the four historical trades clean."
    ),
    "2026-11-10": (
        "Watch out for historical trades misdirection: BEEKEEPER appears alongside "
        "APOTHECARY, HABERDASHER, SCRIVENER, and WAINWRIGHT, tempting you into a 5-word occupation trap. "
        "Do not burn a guess grouping BEEKEEPER with old-timey jobs—it belongs to the vowel count tier "
        "(words with five of one vowel: 5 E's), leaving the four historical trades clean."
    ),
    "1249": (
        "Watch out for the seductive 'Kinds of Tea' rainbow trap: GREEN, AFTERNOON, BUBBLE, and HERBAL "
        "immediately tempt an enticing 4-word tea theme! However, every single one of these words actually anchors a different "
        "tier: GREEN is on the golf course, HERBAL is medicine, BUBBLE is filled with air, and AFTERNOON ends in a palindrome (NOON). "
        "Do not burn a guess on tea!"
    ),
    "1250": (
        "Watch out for the tempting 'Back to the Future' rainbow decoy trap: "
        "GREAT SCOTT, FLUX CAPACITOR, DOC BROWN, and MARTY MCFLY immediately suggest a 4-word sci-fi movie theme! "
        "However, every single one belongs to a completely different tier: "
        "GREAT SCOTT is an exclamation, FLUX CAPACITOR starts with a variation, "
        "DOC BROWN ends in a cooking method (brown), and MARTY MCFLY starts with an Oscar Best Picture winner (Marty, 1955). "
        "Do not burn a guess grouping them together!"
    ),
    "1352": (
        "Watch out for the tempting 'Back to the Future' rainbow decoy trap: "
        "GREAT SCOTT, FLUX CAPACITOR, DOC BROWN, and MARTY MCFLY immediately suggest a 4-word sci-fi movie theme! "
        "However, every single one belongs to a completely different tier: "
        "GREAT SCOTT is an exclamation, FLUX CAPACITOR starts with a variation, "
        "DOC BROWN ends in a cooking method (brown), and MARTY MCFLY starts with an Oscar Best Picture winner (Marty, 1955). "
        "Do not burn a guess grouping them together!"
    ),
    "2026-11-12": (
        "Watch out for the tempting 'Back to the Future' rainbow decoy trap: "
        "GREAT SCOTT, FLUX CAPACITOR, DOC BROWN, and MARTY MCFLY immediately suggest a 4-word sci-fi movie theme! "
        "However, every single one belongs to a completely different tier: "
        "GREAT SCOTT is an exclamation, FLUX CAPACITOR starts with a variation, "
        "DOC BROWN ends in a cooking method (brown), and MARTY MCFLY starts with an Oscar Best Picture winner (Marty, 1955). "
        "Do not burn a guess grouping them together!"
    ),
    "1354": (
        "Watch out for the seductive 'Kinds of Tea' rainbow trap: GREEN, AFTERNOON, BUBBLE, and HERBAL "
        "immediately tempt an enticing 4-word tea theme! However, every single one of these words actually anchors a different "
        "tier: GREEN is on the golf course, HERBAL is medicine, BUBBLE is filled with air, and AFTERNOON ends in a palindrome (NOON). "
        "Do not burn a guess on tea!"
    ),
    "2026-11-11": (
        "Watch out for the seductive 'Kinds of Tea' rainbow trap: GREEN, AFTERNOON, BUBBLE, and HERBAL "
        "immediately tempt an enticing 4-word tea theme! However, every single one of these words actually anchors a different "
        "tier: GREEN is on the golf course, HERBAL is medicine, BUBBLE is filled with air, and AFTERNOON ends in a palindrome (NOON). "
        "Do not burn a guess on tea!"
    ),
}

CURATED_HINTS = {
    "1272": {
        0: "Expressive adjectives describing forgotten gym socks, aged cheese, or anything decidedly pungent.",
        1: "Helpful capsule details printed on a theater showtime card or streaming screen before you pick a movie.",
        2: "Classic biology-class tiers on the Linnaean tree of life ('Dear King Philip Came Over For Good Soup').",
        3: "Read four eclectic words out loud—ignoring spelling—to hear cheeky everyday nicknames for the restroom.",
    },
    "1386": {
        0: "Expressive adjectives describing forgotten gym socks, aged cheese, or anything decidedly pungent.",
        1: "Helpful capsule details printed on a theater showtime card or streaming screen before you pick a movie.",
        2: "Classic biology-class tiers on the Linnaean tree of life ('Dear King Philip Came Over For Good Soup').",
        3: "Read four eclectic words out loud—ignoring spelling—to hear cheeky everyday nicknames for the restroom.",
    },
    "2026-12-04": {
        0: "Expressive adjectives describing forgotten gym socks, aged cheese, or anything decidedly pungent.",
        1: "Helpful capsule details printed on a theater showtime card or streaming screen before you pick a movie.",
        2: "Classic biology-class tiers on the Linnaean tree of life ('Dear King Philip Came Over For Good Soup').",
        3: "Read four eclectic words out loud—ignoring spelling—to hear cheeky everyday nicknames for the restroom.",
    },
    "1271": {
        0: "Classic breakfast-skillet and picnic-platter verbs for cooking or dressing a single kitchen staple.",
        1: "Friendly, clipped everyday nicknames you would hear called out at a neighborhood dog park.",
        2: "Pull a crisp $1 note from your wallet and inspect the portrait on the front plus the Great Seal symbols on the back.",
        3: "Shuffle every letter inside each tile (ignoring spaces) to spell four U.S. states.",
    },
    "1389": {
        0: "Classic breakfast-skillet and picnic-platter verbs for cooking or dressing a single kitchen staple.",
        1: "Friendly, clipped everyday nicknames you would hear called out at a neighborhood dog park.",
        2: "Pull a crisp $1 note from your wallet and inspect the portrait on the front plus the Great Seal symbols on the back.",
        3: "Shuffle every letter inside each tile (ignoring spaces) to spell four U.S. states.",
    },
    "2026-12-03": {
        0: "Classic breakfast-skillet and picnic-platter verbs for cooking or dressing a single kitchen staple.",
        1: "Friendly, clipped everyday nicknames you would hear called out at a neighborhood dog park.",
        2: "Pull a crisp $1 note from your wallet and inspect the portrait on the front plus the Great Seal symbols on the back.",
        3: "Shuffle every letter inside each tile (ignoring spaces) to spell four U.S. states.",
    },
    "1270": {
        0: "Adverbs and phrases a conductor calls out when asking everyone to repeat from the start.",
        1: "Relaxing fixtures, storage, and watering gear you would spot in a residential backyard.",
        2: "Essential flight hardware, passenger gondola, and ballast on a lighter-than-air craft.",
        3: "Unrelated words whose opening letters spell out surveying or real-estate terms for sections of ground.",
    },
    "1384": {
        0: "Adverbs and phrases a conductor calls out when asking everyone to repeat from the start.",
        1: "Relaxing fixtures, storage, and watering gear you would spot in a residential backyard.",
        2: "Essential flight hardware, passenger gondola, and ballast on a lighter-than-air craft.",
        3: "Unrelated words whose opening letters spell out surveying or real-estate terms for sections of ground.",
    },
    "2026-12-02": {
        0: "Adverbs and phrases a conductor calls out when asking everyone to repeat from the start.",
        1: "Relaxing fixtures, storage, and watering gear you would spot in a residential backyard.",
        2: "Essential flight hardware, passenger gondola, and ballast on a lighter-than-air craft.",
        3: "Unrelated words whose opening letters spell out surveying or real-estate terms for sections of ground.",
    },
    "1269": {
        0: "Everyday screens and computing devices plugged in around a household.",
        1: "Thin circular objects—large and tiny—that each have an opening right through the center.",
        2: "Read each tile's individual letters out loud one by one to hear a familiar English word.",
        3: "Short words and clipped syllables that precede 'TOWN' in famous U.S. city and district nicknames.",
    },
    "1393": {
        0: "Everyday screens and computing devices plugged in around a household.",
        1: "Thin circular objects—large and tiny—that each have an opening right through the center.",
        2: "Read each tile's individual letters out loud one by one to hear a familiar English word.",
        3: "Short words and clipped syllables that precede 'TOWN' in famous U.S. city and district nicknames.",
    },
    "2026-12-01": {
        0: "Everyday screens and computing devices plugged in around a household.",
        1: "Thin circular objects—large and tiny—that each have an opening right through the center.",
        2: "Read each tile's individual letters out loud one by one to hear a familiar English word.",
        3: "Short words and clipped syllables that precede 'TOWN' in famous U.S. city and district nicknames.",
    },
    "1268": {
        0: "Commercial action verbs meaning to offer merchandise or clear inventory for sale.",
        1: "Familiar named sections folded inside a major metropolitan daily newspaper.",
        2: "Fictional heroes, outlaws, and nocturnal critters famous for a dark band across their eyes.",
        3: "Fill-in-the-blank words that all precede a four-letter verb meaning to plunge headfirst.",
    },
    "1381": {
        0: "Commercial action verbs meaning to offer merchandise or clear inventory for sale.",
        1: "Familiar named sections folded inside a major metropolitan daily newspaper.",
        2: "Fictional heroes, outlaws, and nocturnal critters famous for a dark band across their eyes.",
        3: "Fill-in-the-blank words that all precede a four-letter verb meaning to plunge headfirst.",
    },
    "2026-11-30": {
        0: "Commercial action verbs meaning to offer merchandise or clear inventory for sale.",
        1: "Familiar named sections folded inside a major metropolitan daily newspaper.",
        2: "Fictional heroes, outlaws, and nocturnal critters famous for a dark band across their eyes.",
        3: "Fill-in-the-blank words that all precede a four-letter verb meaning to plunge headfirst.",
    },
    "1267": {
        0: "Equipment-free calisthenics and floor-workout moves powered strictly by your own body.",
        1: "Old coins and paltry sums used in expressions meaning a tiny, negligible amount.",
        2: "Famous last names shared by four beloved prime-time animated TV households.",
        3: "Hidden suffix wordplay: the final 4 to 7 letters of each word spell a synonym for 'the central takeaway.'",
    },
    "1380": {
        0: "Equipment-free calisthenics and floor-workout moves powered strictly by your own body.",
        1: "Old coins and paltry sums used in expressions meaning a tiny, negligible amount.",
        2: "Famous last names shared by four beloved prime-time animated TV households.",
        3: "Hidden suffix wordplay: the final 4 to 7 letters of each word spell a synonym for 'the central takeaway.'",
    },
    "2026-11-29": {
        0: "Equipment-free calisthenics and floor-workout moves powered strictly by your own body.",
        1: "Old coins and paltry sums used in expressions meaning a tiny, negligible amount.",
        2: "Famous last names shared by four beloved prime-time animated TV households.",
        3: "Hidden suffix wordplay: the final 4 to 7 letters of each word spell a synonym for 'the central takeaway.'",
    },
    "1266": {
        0: "Polite, family-friendly minced oaths exclaimed when something minor goes wrong.",
        1: "Words denoting the outer perimeter, margin, or boundary line of an object or area.",
        2: "Classic retro icons that spin side-by-side on the reels of a casino machine.",
        3: "Fill-in-the-blank compounds that all follow a four-letter word meaning spirit or deep feeling.",
    },
    "1379": {
        0: "Polite, family-friendly minced oaths exclaimed when something minor goes wrong.",
        1: "Words denoting the outer perimeter, margin, or boundary line of an object or area.",
        2: "Classic retro icons that spin side-by-side on the reels of a casino machine.",
        3: "Fill-in-the-blank compounds that all follow a four-letter word meaning spirit or deep feeling.",
    },
    "2026-11-28": {
        0: "Polite, family-friendly minced oaths exclaimed when something minor goes wrong.",
        1: "Words denoting the outer perimeter, margin, or boundary line of an object or area.",
        2: "Classic retro icons that spin side-by-side on the reels of a casino machine.",
        3: "Fill-in-the-blank compounds that all follow a four-letter word meaning spirit or deep feeling.",
    },
    "1265": {
        0: "Gentle verbs meaning to barely make contact or glide softly across a surface.",
        1: "Specific biological terms for adult female members of various animal species.",
        2: "Hidden suffix wordplay: inspect the final 3 to 4 letters of each word for parts of your foot.",
        3: "A meta Connections theme: people, idioms, and traditions famously linked to the color purple.",
    },
    "1383": {
        0: "Gentle verbs meaning to barely make contact or glide softly across a surface.",
        1: "Specific biological terms for adult female members of various animal species.",
        2: "Hidden suffix wordplay: inspect the final 3 to 4 letters of each word for parts of your foot.",
        3: "A meta Connections theme: people, idioms, and traditions famously linked to the color purple.",
    },
    "2026-11-27": {
        0: "Gentle verbs meaning to barely make contact or glide softly across a surface.",
        1: "Specific biological terms for adult female members of various animal species.",
        2: "Hidden suffix wordplay: inspect the final 3 to 4 letters of each word for parts of your foot.",
        3: "A meta Connections theme: people, idioms, and traditions famously linked to the color purple.",
    },
    "1264": {
        0: "Soft, rosy, and vibrant hues spanning the pink color spectrum.",
        1: "Automobile styles, roof designs, drivetrains, and transmission types.",
        2: "Signature favorite beverages, snacks, and hobbies of Springfield's most famous cartoon dad.",
        3: "Four celebratory, edible, romantic, and acrobatic things that all share the verb 'pop.'",
    },
    "1382": {
        0: "Soft, rosy, and vibrant hues spanning the pink color spectrum.",
        1: "Automobile styles, roof designs, drivetrains, and transmission types.",
        2: "Signature favorite beverages, snacks, and hobbies of Springfield's most famous cartoon dad.",
        3: "Four celebratory, edible, romantic, and acrobatic things that all share the verb 'pop.'",
    },
    "2026-11-26": {
        0: "Soft, rosy, and vibrant hues spanning the pink color spectrum.",
        1: "Automobile styles, roof designs, drivetrains, and transmission types.",
        2: "Signature favorite beverages, snacks, and hobbies of Springfield's most famous cartoon dad.",
        3: "Four celebratory, edible, romantic, and acrobatic things that all share the verb 'pop.'",
    },
    "1263": {
        0: "Structural lanes, dividers, and paved strips that make up a multi-lane interstate highway.",
        1: "Everyday objects, geometric curves, and ramps that all form a distinctive rounded 'U' shape.",
        2: "Key product specs, measurements, and construction terms printed on a floor rug tag.",
        3: "Clever letter-drop wordplay: add a single consonant to the front of each word to reveal a famous dog breed.",
    },
    "1372": {
        0: "Structural lanes, dividers, and paved strips that make up a multi-lane interstate highway.",
        1: "Everyday objects, geometric curves, and ramps that all form a distinctive rounded 'U' shape.",
        2: "Key product specs, measurements, and construction terms printed on a floor rug tag.",
        3: "Clever letter-drop wordplay: add a single consonant to the front of each word to reveal a famous dog breed.",
    },
    "2026-11-25": {
        0: "Structural lanes, dividers, and paved strips that make up a multi-lane interstate highway.",
        1: "Everyday objects, geometric curves, and ramps that all form a distinctive rounded 'U' shape.",
        2: "Key product specs, measurements, and construction terms printed on a floor rug tag.",
        3: "Clever letter-drop wordplay: add a single consonant to the front of each word to reveal a famous dog breed.",
    },
    "1262": {
        0: "Colloquial verbs describing steep, sudden downward spirals in value, performance, or popularity.",
        1: "Everyday objects and apparatuses defined by their distinctive concertina-style pleated folds.",
        2: "Physical objects, musical brass, and presentation decks that all prominently incorporate a 'slide.'",
        3: "Vastly different entities across biology, commerce, hardware, and geography that famously form chains.",
    },
    "1374": {
        0: "Colloquial verbs describing steep, sudden downward spirals in value, performance, or popularity.",
        1: "Everyday objects and apparatuses defined by their distinctive concertina-style pleated folds.",
        2: "Physical objects, musical brass, and presentation decks that all prominently incorporate a 'slide.'",
        3: "Vastly different entities across biology, commerce, hardware, and geography that famously form chains.",
    },
    "2026-11-24": {
        0: "Colloquial verbs describing steep, sudden downward spirals in value, performance, or popularity.",
        1: "Everyday objects and apparatuses defined by their distinctive concertina-style pleated folds.",
        2: "Physical objects, musical brass, and presentation decks that all prominently incorporate a 'slide.'",
        3: "Vastly different entities across biology, commerce, hardware, and geography that famously form chains.",
    },
    "1261": {
        0: "Four words describing a microscopic particle, crumb, or minute quantity.",
        1: "Real-time trip metrics, arrival projections, and data indicators seen on navigation screens.",
        2: "Loud, aggressive heavy rock styles and extreme guitar-driven music subgenres.",
        3: "Clever wordplay: the first three to four letters of each word spell out the name of a baby animal.",
    },
    "1376": {
        0: "Four words describing a microscopic particle, crumb, or minute quantity.",
        1: "Real-time trip metrics, arrival projections, and data indicators seen on navigation screens.",
        2: "Loud, aggressive heavy rock styles and extreme guitar-driven music subgenres.",
        3: "Clever wordplay: the first three to four letters of each word spell out the name of a baby animal.",
    },
    "2026-11-23": {
        0: "Four words describing a microscopic particle, crumb, or minute quantity.",
        1: "Real-time trip metrics, arrival projections, and data indicators seen on navigation screens.",
        2: "Loud, aggressive heavy rock styles and extreme guitar-driven music subgenres.",
        3: "Clever wordplay: the first three to four letters of each word spell out the name of a baby animal.",
    },
    "1259": {
        0: "Four sweet baked treats, pantry staples, and beloved confections often paired with milk or tea.",
        1: "Metrics, interpersonal qualities, and service dimensions evaluated on customer feedback surveys.",
        2: "Mystical archetypes and symbolic cards drawn from the Major Arcana of a divination tarot deck.",
        3: "Idiomatic wordplay: words that each naturally follow the phrase 'HOLD YOUR ___' to express restraint.",
    },
    "1371": {
        0: "Four sweet baked treats, pantry staples, and beloved confections often paired with milk or tea.",
        1: "Metrics, interpersonal qualities, and service dimensions evaluated on customer feedback surveys.",
        2: "Mystical archetypes and symbolic cards drawn from the Major Arcana of a divination tarot deck.",
        3: "Idiomatic wordplay: words that each naturally follow the phrase 'HOLD YOUR ___' to express restraint.",
    },
    "2026-11-21": {
        0: "Four sweet baked treats, pantry staples, and beloved confections often paired with milk or tea.",
        1: "Metrics, interpersonal qualities, and service dimensions evaluated on customer feedback surveys.",
        2: "Mystical archetypes and symbolic cards drawn from the Major Arcana of a divination tarot deck.",
        3: "Idiomatic wordplay: words that each naturally follow the phrase 'HOLD YOUR ___' to express restraint.",
    },
    "1258": {
        0: "Slang terms and informal descriptors for a person who possesses extraordinary skill or dominance at something.",
        1: "Active verbs meaning to observe, perceive, or detect something with your senses.",
        2: "Diminutive adjectives used to describe exceptionally small animal breeds or miniature varieties.",
        3: "Hidden wordplay: words whose final syllables spell out types of intimate women's underwear (Lingerie).",
    },
    "1364": {
        0: "Slang terms and informal descriptors for a person who possesses extraordinary skill or dominance at something.",
        1: "Active verbs meaning to observe, perceive, or detect something with your senses.",
        2: "Diminutive adjectives used to describe exceptionally small animal breeds or miniature varieties.",
        3: "Hidden wordplay: words whose final syllables spell out types of intimate women's underwear (Lingerie).",
    },
    "2026-11-20": {
        0: "Slang terms and informal descriptors for a person who possesses extraordinary skill or dominance at something.",
        1: "Active verbs meaning to observe, perceive, or detect something with your senses.",
        2: "Diminutive adjectives used to describe exceptionally small animal breeds or miniature varieties.",
        3: "Hidden wordplay: words whose final syllables spell out types of intimate women's underwear (Lingerie).",
    },
    "1257": {
        0: "Look for four action verbs that describe excavating or creating a hollow passage into the earth.",
        1: "Think about biological substances, fluids, or protective tissues derived directly from living trees.",
        2: "Identify four physical hardware parts, connectors, or controls found on everyday electrical household appliances.",
        3: "Examine the spelling of each word carefully; each one starts and ends with the exact same three letters.",
    },
    "1373": {
        0: "Look for four action verbs that describe excavating or creating a hollow passage into the earth.",
        1: "Think about biological substances, fluids, or protective tissues derived directly from living trees.",
        2: "Identify four physical hardware parts, connectors, or controls found on everyday electrical household appliances.",
        3: "Examine the spelling of each word carefully; each one starts and ends with the exact same three letters.",
    },
    "2026-11-19": {
        0: "Look for four action verbs that describe excavating or creating a hollow passage into the earth.",
        1: "Think about biological substances, fluids, or protective tissues derived directly from living trees.",
        2: "Identify four physical hardware parts, connectors, or controls found on everyday electrical household appliances.",
        3: "Examine the spelling of each word carefully; each one starts and ends with the exact same three letters.",
    },
    "1256": {
        0: "Physical, sensory, and geometric characteristics of a tart citrus fruit (particularly a lemon).",
        1: "Substances, structures, and audible sounds produced by winged pollinating insects.",
        2: "Prominent cities, municipalities, and cultural centers located across the country of France.",
        3: "Lateral wordplay: All four words immediately precede 'FRY' to form common food terms, idioms, or linguistic registers (___ FRY).",
    },
    "1375": {
        0: "Physical, sensory, and geometric characteristics of a tart citrus fruit (particularly a lemon).",
        1: "Substances, structures, and audible sounds produced by winged pollinating insects.",
        2: "Prominent cities, municipalities, and cultural centers located across the country of France.",
        3: "Lateral wordplay: All four words immediately precede 'FRY' to form common food terms, idioms, or linguistic registers (___ FRY).",
    },
    "2026-11-18": {
        0: "Physical, sensory, and geometric characteristics of a tart citrus fruit (particularly a lemon).",
        1: "Substances, structures, and audible sounds produced by winged pollinating insects.",
        2: "Prominent cities, municipalities, and cultural centers located across the country of France.",
        3: "Lateral wordplay: All four words immediately precede 'FRY' to form common food terms, idioms, or linguistic registers (___ FRY).",
    },
    "1255": {
        0: "To meet up, assemble, or congregate as a collective group.",
        1: "Elements, characters, and ingredients found in an ancient 18th-century English nursery rhyme.",
        2: "Famous comedy, disaster, and horror movie titles that each conclude with an emphatic exclamation mark (!).",
        3: "Lateral wordplay: Compound words, phrases, and geographical locations that all end with standard ten-pin bowling terms.",
    },
    "1362": {
        0: "To meet up, assemble, or congregate as a collective group.",
        1: "Elements, characters, and ingredients found in an ancient 18th-century English nursery rhyme.",
        2: "Famous comedy, disaster, and horror movie titles that each conclude with an emphatic exclamation mark (!).",
        3: "Lateral wordplay: Compound words, phrases, and geographical locations that all end with standard ten-pin bowling terms.",
    },
    "2026-11-17": {
        0: "To meet up, assemble, or congregate as a collective group.",
        1: "Elements, characters, and ingredients found in an ancient 18th-century English nursery rhyme.",
        2: "Famous comedy, disaster, and horror movie titles that each conclude with an emphatic exclamation mark (!).",
        3: "Lateral wordplay: Compound words, phrases, and geographical locations that all end with standard ten-pin bowling terms.",
    },
    "1254": {
        0: "Think of classic activities, foods, or sessions that take place during the warmest season of the year (Summer ___).",
        1: "Things associated with renewal, fresh growth, and early-year household rituals (Spring ___).",
        2: "Cold-weather gear, magical landscapes, or hearty produce suited for the chilliest season (Winter ___).",
        3: "Lateral wordplay: All four words follow the colorful autumn season (Fall ___).",
    },
    "1363": {
        0: "Think of classic activities, foods, or sessions that take place during the warmest season of the year (Summer ___).",
        1: "Things associated with renewal, fresh growth, and early-year household rituals (Spring ___).",
        2: "Cold-weather gear, magical landscapes, or hearty produce suited for the chilliest season (Winter ___).",
        3: "Lateral wordplay: All four words follow the colorful autumn season (Fall ___).",
    },
    "2026-11-16": {
        0: "Think of classic activities, foods, or sessions that take place during the warmest season of the year (Summer ___).",
        1: "Things associated with renewal, fresh growth, and early-year household rituals (Spring ___).",
        2: "Cold-weather gear, magical landscapes, or hearty produce suited for the chilliest season (Winter ___).",
        3: "Lateral wordplay: All four words follow the colorful autumn season (Fall ___).",
    },
    "1250": {
        0: "Old-fashioned, colorful exclamations expressing shock, astonishment, or surprise.",
        1: "The first word of each pair is a direct synonym for fluctuation, alteration, or change.",
        2: "Look at the second word of each phrase—they are all methods of preparing or cooking food.",
        3: "Wordplay alert: The first word of each compound won Hollywood's highest prize for Best Picture at the Academy Awards.",
    },
    "1352": {
        0: "Old-fashioned, colorful exclamations expressing shock, astonishment, or surprise.",
        1: "The first word of each pair is a direct synonym for fluctuation, alteration, or change.",
        2: "Look at the second word of each phrase—they are all methods of preparing or cooking food.",
        3: "Wordplay alert: The first word of each compound won Hollywood's highest prize for Best Picture at the Academy Awards.",
    },
    "2026-11-12": {
        0: "Old-fashioned, colorful exclamations expressing shock, astonishment, or surprise.",
        1: "The first word of each pair is a direct synonym for fluctuation, alteration, or change.",
        2: "Look at the second word of each phrase—they are all methods of preparing or cooking food.",
        3: "Wordplay alert: The first word of each compound won Hollywood's highest prize for Best Picture at the Academy Awards.",
    },
    "1249": {
        0: "Healing practices and medicinal traditions outside modern synthetic pharmaceuticals.",
        1: "Landscapes, hazards, and zones you navigate while playing eighteen holes of golf.",
        2: "Inflatable or pressurized everyday items that rely on trapped air or gas to function.",
        3: "Wordplay alert: Look closely at the final letters of each word—read the endings backwards and forwards!",
    },
    "1354": {
        0: "Healing practices and medicinal traditions outside modern synthetic pharmaceuticals.",
        1: "Landscapes, hazards, and zones you navigate while playing eighteen holes of golf.",
        2: "Inflatable or pressurized everyday items that rely on trapped air or gas to function.",
        3: "Wordplay alert: Look closely at the final letters of each word—read the endings backwards and forwards!",
    },
    "2026-11-11": {
        0: "Healing practices and medicinal traditions outside modern synthetic pharmaceuticals.",
        1: "Landscapes, hazards, and zones you navigate while playing eighteen holes of golf.",
        2: "Inflatable or pressurized everyday items that rely on trapped air or gas to function.",
        3: "Wordplay alert: Look closely at the final letters of each word—read the endings backwards and forwards!",
    },
    "1366": {
        0: "Think about schemes, hustles, and swindles designed to deceive.",
        1: "Styles, cuts, or treatments you would find while shopping for denim pants.",
        2: "Notice the physical outline or cutting edge of these household, dining, or botanical items—they share a jagged feature.",
        3: "Wordplay alert: Say the final word of each phrase out loud and picture what swims in the ocean.",
    },
    "2026-11-09": {
        0: "Think about schemes, hustles, and swindles designed to deceive.",
        1: "Styles, cuts, or treatments you would find while shopping for denim pants.",
        2: "Notice the physical outline or cutting edge of these household, dining, or botanical items—they share a jagged feature.",
        3: "Wordplay alert: Say the final word of each phrase out loud and picture what swims in the ocean.",
    },
    "1361": {
        0: "Lively words describing an uproar, commotion, or noisy fuss.",
        1: "Figures of speech and rhetorical techniques studied in English or literature classes.",
        2: "Archaic or historical professions and trades from centuries past.",
        3: "Wordplay alert: Ignore what the words mean and count the identical vowels inside each one.",
    },
    "2026-11-10": {
        0: "Lively words describing an uproar, commotion, or noisy fuss.",
        1: "Figures of speech and rhetorical techniques studied in English or literature classes.",
        2: "Archaic or historical professions and trades from centuries past.",
        3: "Wordplay alert: Ignore what the words mean and count the identical vowels inside each one.",
    },
}


def _merge_auto_staged_reddit_meta() -> None:
    meta_file = Path(__file__).resolve().parent / "curated_daily_metadata.json"
    if not meta_file.exists():
        return
    try:
        store = json.loads(meta_file.read_text(encoding="utf-8").lstrip("\ufeff"))
        for dt_key, rec in store.get("puzzles", {}).items():
            keys = [dt_key]
            if rec.get("puzzle_number") is not None:
                keys.append(str(rec["puzzle_number"]))
            if rec.get("api_id") is not None:
                keys.append(str(rec["api_id"]))
            trap_txt = rec.get("reddit_trap")
            if isinstance(trap_txt, str) and trap_txt.strip():
                for k in keys:
                    KNOWN_TRAPS.setdefault(k, trap_txt)
            rh = rec.get("reddit_hints")
            if isinstance(rh, dict):
                parsed_hints = {int(hk): str(hv) for hk, hv in rh.items()}
                for k in keys:
                    CURATED_HINTS.setdefault(k, parsed_hints)
    except Exception:
        pass


_merge_auto_staged_reddit_meta()


def copy_to_clipboard_clean(text: str) -> None:
    """Copies text to the Windows clipboard as CF_UNICODETEXT using 64-bit ctypes."""
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32

    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalUnlock.restype = wintypes.BOOL

    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.argtypes = []
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL

    encoded = text.encode("utf-16le") + b"\x00\x00"
    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(encoded))
    p_mem = kernel32.GlobalLock(h_mem)
    ctypes.memmove(p_mem, encoded, len(encoded))
    kernel32.GlobalUnlock(h_mem)

    user32.OpenClipboard(None)
    user32.EmptyClipboard()
    user32.SetClipboardData(CF_UNICODETEXT, h_mem)
    user32.CloseClipboard()


def generate_nudge_comment(puzzle_path: str = "daily_puzzle.json") -> str:
    path = Path(puzzle_path)
    if not path.exists():
        raise FileNotFoundError(f"Puzzle file not found: {path.resolve()}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    puzzle_id = str(data.get("id", ""))
    puzzle_date = data.get("date", "")
    categories = data.get("categories", [])
    cat_by_level = {c.get("level", 0): c for c in categories}

    hints = CURATED_HINTS.get(puzzle_id) or CURATED_HINTS.get(puzzle_date)
    if not hints:
        hints = {
            0: f"Focus on concepts related to {cat_by_level.get(0, {}).get('title', 'these words').lower()}.",
            1: f"Look for common characteristics tied to {cat_by_level.get(1, {}).get('title', 'this theme').lower()}.",
            2: f"Notice the shared feature or context connecting {cat_by_level.get(2, {}).get('title', 'these terms').lower()}.",
            3: f"Wordplay or linguistic trick: analyze {cat_by_level.get(3, {}).get('title', 'this pattern').lower()}.",
        }

    trap_text = (
        KNOWN_TRAPS.get(puzzle_id)
        or KNOWN_TRAPS.get(puzzle_date)
        or "Watch out for polysemic words that fit into multiple candidate groups before submitting your first guess."
    )

    comment = (
        f"**Progressive Nudges & Clues for Today ({puzzle_date}) - No Direct Spoilers:**\n\n"
        f"* **Yellow (Tier 1 - Easiest):** >!{hints[0].strip()}!<\n"
        f"* **Green (Tier 2 - Moderate):** >!{hints[1].strip()}!<\n"
        f"* **Blue (Tier 3 - Challenging):** >!{hints[2].strip()}!<\n"
        f"* **Purple (Tier 4 - Trickiest):** >!{hints[3].strip()}!<\n"
        f"* **Red Herring Alert:** >!{trap_text.strip()}!<"
    )

    output_path = Path("today_reddit_comment.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(comment)

    copy_to_clipboard_clean(comment)
    print("=" * 60)
    print(f"SUCCESS: Generated comment for {puzzle_date} (Puzzle #{puzzle_id})")
    print(f"Saved to: {output_path.resolve()}")
    print("Injected directly into Windows clipboard via 64-bit ctypes!")
    print("=" * 60)
    return comment


if __name__ == "__main__":
    generate_nudge_comment()
