import json
from pathlib import Path
from datetime import datetime

INDEX_HINTS = {
    "1272": {
        "difficulty": "3.7 / 5 (Double 5-Word Overlaps & Phonetic Slang)",
        "dynamic": "Pause on two tempting 5th-tile overlaps: CANNES beside the movie-listing terms (CAST, RATING, RUNTIME, SYNOPSIS) and RANK right above the biology tiers (CLASS, FAMILY, KINGDOM, ORDER)!",
        "nudges": [
            "Expressive adjectives describing forgotten gym socks, aged cheese, or anything decidedly pungent.",
            "Helpful capsule details printed on a theater showtime card or streaming screen before you pick a movie.",
            "Classic biology-class tiers on the Linnaean tree of life ('Dear King Philip Came Over For Good Soup').",
            "Read four eclectic words out loud—ignoring spelling—to hear cheeky everyday nicknames for the restroom."
        ],
        "category_hints": {
            "yellow": "Words meaning malodorous, smelly, or strong to the nose.",
            "green": "Metadata you check on a streaming app to see who stars in a film, what it's about, and how long it runs.",
            "blue": "Scientific classification levels between Domain and Genus.",
            "purple": "Sound-alikes for four informal washroom nicknames ('can', 'john', 'loo', and 'throne')."
        },
        "trap": {
            "title": "CANNES CINEMA & RANK TAXONOMY OVERLAPS",
            "body": "<strong>CANNES</strong> invites a fifth movie link beside <strong>SYNOPSIS and RUNTIME</strong>, while <strong>RANK</strong> sits above <strong>ORDER</strong> to mimic a fifth taxonomic tier (and <strong>THROWN + CAST</strong> tease tossing verbs)! Pairing <strong>RANK</strong> with <strong>FOUL, FUNKY, and RIPE</strong> and reading <strong>CANNES</strong> aloud unlocks every group.",
            "bullets": [
                "<strong>FOUL, FUNKY, RANK, RIPE</strong> belong to Yellow (Stinky).",
                "<strong>CAST, RATING, RUNTIME, SYNOPSIS</strong> belong to Green (Movie Listing Info).",
                "<strong>CLASS, FAMILY, KINGDOM, ORDER</strong> belong to Blue (Taxonomic Ranks).",
                "<strong>CANNES, JAWN, LIEU, THROWN</strong> belong to Purple (Homophones of Slang for Toilet)."
            ],
            "warning": "Keep RANK out of the biology tiers and CANNES out of the movie listing—test sound-alikes aloud!"
        }
    },
    "1386": {
        "difficulty": "3.7 / 5 (Double 5-Word Overlaps & Phonetic Slang)",
        "dynamic": "Pause on two tempting 5th-tile overlaps: CANNES beside the movie-listing terms (CAST, RATING, RUNTIME, SYNOPSIS) and RANK right above the biology tiers (CLASS, FAMILY, KINGDOM, ORDER)!",
        "nudges": [
            "Expressive adjectives describing forgotten gym socks, aged cheese, or anything decidedly pungent.",
            "Helpful capsule details printed on a theater showtime card or streaming screen before you pick a movie.",
            "Classic biology-class tiers on the Linnaean tree of life ('Dear King Philip Came Over For Good Soup').",
            "Read four eclectic words out loud—ignoring spelling—to hear cheeky everyday nicknames for the restroom."
        ],
        "category_hints": {
            "yellow": "Words meaning malodorous, smelly, or strong to the nose.",
            "green": "Metadata you check on a streaming app to see who stars in a film, what it's about, and how long it runs.",
            "blue": "Scientific classification levels between Domain and Genus.",
            "purple": "Sound-alikes for four informal washroom nicknames ('can', 'john', 'loo', and 'throne')."
        },
        "trap": {
            "title": "CANNES CINEMA & RANK TAXONOMY OVERLAPS",
            "body": "<strong>CANNES</strong> invites a fifth movie link beside <strong>SYNOPSIS and RUNTIME</strong>, while <strong>RANK</strong> sits above <strong>ORDER</strong> to mimic a fifth taxonomic tier (and <strong>THROWN + CAST</strong> tease tossing verbs)! Pairing <strong>RANK</strong> with <strong>FOUL, FUNKY, and RIPE</strong> and reading <strong>CANNES</strong> aloud unlocks every group.",
            "bullets": [
                "<strong>FOUL, FUNKY, RANK, RIPE</strong> belong to Yellow (Stinky).",
                "<strong>CAST, RATING, RUNTIME, SYNOPSIS</strong> belong to Green (Movie Listing Info).",
                "<strong>CLASS, FAMILY, KINGDOM, ORDER</strong> belong to Blue (Taxonomic Ranks).",
                "<strong>CANNES, JAWN, LIEU, THROWN</strong> belong to Purple (Homophones of Slang for Toilet)."
            ],
            "warning": "Keep RANK out of the biology tiers and CANNES out of the movie listing—test sound-alikes aloud!"
        }
    },
    "2026-12-04": {
        "difficulty": "3.7 / 5 (Double 5-Word Overlaps & Phonetic Slang)",
        "dynamic": "Pause on two tempting 5th-tile overlaps: CANNES beside the movie-listing terms (CAST, RATING, RUNTIME, SYNOPSIS) and RANK right above the biology tiers (CLASS, FAMILY, KINGDOM, ORDER)!",
        "nudges": [
            "Expressive adjectives describing forgotten gym socks, aged cheese, or anything decidedly pungent.",
            "Helpful capsule details printed on a theater showtime card or streaming screen before you pick a movie.",
            "Classic biology-class tiers on the Linnaean tree of life ('Dear King Philip Came Over For Good Soup').",
            "Read four eclectic words out loud—ignoring spelling—to hear cheeky everyday nicknames for the restroom."
        ],
        "category_hints": {
            "yellow": "Words meaning malodorous, smelly, or strong to the nose.",
            "green": "Metadata you check on a streaming app to see who stars in a film, what it's about, and how long it runs.",
            "blue": "Scientific classification levels between Domain and Genus.",
            "purple": "Sound-alikes for four informal washroom nicknames ('can', 'john', 'loo', and 'throne')."
        },
        "trap": {
            "title": "CANNES CINEMA & RANK TAXONOMY OVERLAPS",
            "body": "<strong>CANNES</strong> invites a fifth movie link beside <strong>SYNOPSIS and RUNTIME</strong>, while <strong>RANK</strong> sits above <strong>ORDER</strong> to mimic a fifth taxonomic tier (and <strong>THROWN + CAST</strong> tease tossing verbs)! Pairing <strong>RANK</strong> with <strong>FOUL, FUNKY, and RIPE</strong> and reading <strong>CANNES</strong> aloud unlocks every group.",
            "bullets": [
                "<strong>FOUL, FUNKY, RANK, RIPE</strong> belong to Yellow (Stinky).",
                "<strong>CAST, RATING, RUNTIME, SYNOPSIS</strong> belong to Green (Movie Listing Info).",
                "<strong>CLASS, FAMILY, KINGDOM, ORDER</strong> belong to Blue (Taxonomic Ranks).",
                "<strong>CANNES, JAWN, LIEU, THROWN</strong> belong to Purple (Homophones of Slang for Toilet)."
            ],
            "warning": "Keep RANK out of the biology tiers and CANNES out of the movie listing—test sound-alikes aloud!"
        }
    },
    "1271": {
        "difficulty": "3.8 / 5 (Row-1 Cryptic Anagram Wink & POS Disguises)",
        "dynamic": "Enjoy Row 1's clever cryptic wink—scrambling the letters of WASHINGTON gives SAW NOTHING right beside SCRAMBLE! Also watch out for CHOW & PIT near the cooking verbs and TAXES near WASHINGTON & EAGLE.",
        "nudges": [
            "Classic breakfast-skillet and picnic-platter verbs for cooking or dressing a single kitchen staple.",
            "Friendly, clipped everyday nicknames you would hear called out at a neighborhood dog park.",
            "Pull a crisp $1 note from your wallet and inspect the portrait on the front plus the Great Seal symbols on the back.",
            "Shuffle every letter inside each tile (ignoring spaces) to spell four U.S. states."
        ],
        "category_hints": {
            "yellow": "Four culinary verbs you can perform on an egg (including a tangy picnic favorite!).",
            "green": "Affectionate shorthand names for four beloved canine breeds and crossbreeds.",
            "blue": "Iconic engravings printed on the front and back of U.S. one-dollar currency.",
            "purple": "Treat all four tiles as letter scrambles that rearrange into states from New England to the Southwest."
        },
        "trap": {
            "title": "WASHINGTON SCRAMBLE, BBQ & CIVIC OVERLAPS",
            "body": "<strong>WASHINGTON, EAGLE, and TAXES</strong> tempt a U.S. civic/IRS theme, while <strong>CHOW and PIT</strong> flirt with cooking alongside <strong>SCRAMBLE, FRY, and BOIL</strong>, and <strong>DOODLE + ANIME</strong> tease drawing styles! Spotting <strong>DEVIL</strong> as an egg verb and <strong>CHOW, DOODLE, LAB, and PIT</strong> as dog nicknames clears the whole board.",
            "bullets": [
                "<strong>BOIL, DEVIL, FRY, SCRAMBLE</strong> belong to Yellow (Ways to Prepare an Egg).",
                "<strong>CHOW, DOODLE, LAB, PIT</strong> belong to Green (Kinds of Dogs, Informally).",
                "<strong>EAGLE, EYE, PYRAMID, WASHINGTON</strong> belong to Blue (Seen on a U.S. Dollar Bill).",
                "<strong>ANIME, RAN MADLY, SAW NOTHING, TAXES</strong> belong to Purple (State Anagrams)."
            ],
            "warning": "Hold off on grouping TAXES with WASHINGTON and EAGLE—rearrange the letters of TAXES first!"
        }
    },
    "1389": {
        "difficulty": "3.8 / 5 (Row-1 Cryptic Anagram Wink & POS Disguises)",
        "dynamic": "Enjoy Row 1's clever cryptic wink—scrambling the letters of WASHINGTON gives SAW NOTHING right beside SCRAMBLE! Also watch out for CHOW & PIT near the cooking verbs and TAXES near WASHINGTON & EAGLE.",
        "nudges": [
            "Classic breakfast-skillet and picnic-platter verbs for cooking or dressing a single kitchen staple.",
            "Friendly, clipped everyday nicknames you would hear called out at a neighborhood dog park.",
            "Pull a crisp $1 note from your wallet and inspect the portrait on the front plus the Great Seal symbols on the back.",
            "Shuffle every letter inside each tile (ignoring spaces) to spell four U.S. states."
        ],
        "category_hints": {
            "yellow": "Four culinary verbs you can perform on an egg (including a tangy picnic favorite!).",
            "green": "Affectionate shorthand names for four beloved canine breeds and crossbreeds.",
            "blue": "Iconic engravings printed on the front and back of U.S. one-dollar currency.",
            "purple": "Treat all four tiles as letter scrambles that rearrange into states from New England to the Southwest."
        },
        "trap": {
            "title": "WASHINGTON SCRAMBLE, BBQ & CIVIC OVERLAPS",
            "body": "<strong>WASHINGTON, EAGLE, and TAXES</strong> tempt a U.S. civic/IRS theme, while <strong>CHOW and PIT</strong> flirt with cooking alongside <strong>SCRAMBLE, FRY, and BOIL</strong>, and <strong>DOODLE + ANIME</strong> tease drawing styles! Spotting <strong>DEVIL</strong> as an egg verb and <strong>CHOW, DOODLE, LAB, and PIT</strong> as dog nicknames clears the whole board.",
            "bullets": [
                "<strong>BOIL, DEVIL, FRY, SCRAMBLE</strong> belong to Yellow (Ways to Prepare an Egg).",
                "<strong>CHOW, DOODLE, LAB, PIT</strong> belong to Green (Kinds of Dogs, Informally).",
                "<strong>EAGLE, EYE, PYRAMID, WASHINGTON</strong> belong to Blue (Seen on a U.S. Dollar Bill).",
                "<strong>ANIME, RAN MADLY, SAW NOTHING, TAXES</strong> belong to Purple (State Anagrams)."
            ],
            "warning": "Hold off on grouping TAXES with WASHINGTON and EAGLE—rearrange the letters of TAXES first!"
        }
    },
    "2026-12-03": {
        "difficulty": "3.8 / 5 (Row-1 Cryptic Anagram Wink & POS Disguises)",
        "dynamic": "Enjoy Row 1's clever cryptic wink—scrambling the letters of WASHINGTON gives SAW NOTHING right beside SCRAMBLE! Also watch out for CHOW & PIT near the cooking verbs and TAXES near WASHINGTON & EAGLE.",
        "nudges": [
            "Classic breakfast-skillet and picnic-platter verbs for cooking or dressing a single kitchen staple.",
            "Friendly, clipped everyday nicknames you would hear called out at a neighborhood dog park.",
            "Pull a crisp $1 note from your wallet and inspect the portrait on the front plus the Great Seal symbols on the back.",
            "Shuffle every letter inside each tile (ignoring spaces) to spell four U.S. states."
        ],
        "category_hints": {
            "yellow": "Four culinary verbs you can perform on an egg (including a tangy picnic favorite!).",
            "green": "Affectionate shorthand names for four beloved canine breeds and crossbreeds.",
            "blue": "Iconic engravings printed on the front and back of U.S. one-dollar currency.",
            "purple": "Treat all four tiles as letter scrambles that rearrange into states from New England to the Southwest."
        },
        "trap": {
            "title": "WASHINGTON SCRAMBLE, BBQ & CIVIC OVERLAPS",
            "body": "<strong>WASHINGTON, EAGLE, and TAXES</strong> tempt a U.S. civic/IRS theme, while <strong>CHOW and PIT</strong> flirt with cooking alongside <strong>SCRAMBLE, FRY, and BOIL</strong>, and <strong>DOODLE + ANIME</strong> tease drawing styles! Spotting <strong>DEVIL</strong> as an egg verb and <strong>CHOW, DOODLE, LAB, and PIT</strong> as dog nicknames clears the whole board.",
            "bullets": [
                "<strong>BOIL, DEVIL, FRY, SCRAMBLE</strong> belong to Yellow (Ways to Prepare an Egg).",
                "<strong>CHOW, DOODLE, LAB, PIT</strong> belong to Green (Kinds of Dogs, Informally).",
                "<strong>EAGLE, EYE, PYRAMID, WASHINGTON</strong> belong to Blue (Seen on a U.S. Dollar Bill).",
                "<strong>ANIME, RAN MADLY, SAW NOTHING, TAXES</strong> belong to Purple (State Anagrams)."
            ],
            "warning": "Hold off on grouping TAXES with WASHINGTON and EAGLE—rearrange the letters of TAXES first!"
        }
    },
    "1270": {
        "difficulty": "3.7 / 5 (Row-1 Movie Quote Rainbow Herring)",
        "dynamic": "Smile at Row 1's playful 'Silence of the Lambs' lineup (LOTION, BASKET, HOSE, AGAIN)—it's a classic 4-color Rainbow Herring, and TRACTOR isn't grouped with the backyard items!",
        "nudges": [
            "Adverbs and phrases a conductor calls out when asking everyone to repeat from the start.",
            "Relaxing fixtures, storage, and watering gear you would spot in a residential backyard.",
            "Essential flight hardware, passenger gondola, and ballast on a lighter-than-air craft.",
            "Unrelated words whose opening letters spell out surveying or real-estate terms for sections of ground."
        ],
        "category_hints": {
            "yellow": "Words meaning to repeat an action one additional time from the beginning.",
            "green": "Everyday outdoor items found out on the lawn behind a house.",
            "blue": "Look upward: envelope, wicker gondola, propane flame unit, and mooring ballast.",
            "purple": "Slice the opening 3 to 6 letters off each word to uncover four synonyms for a piece of land."
        },
        "trap": {
            "title": "SILENCE OF THE LAMBS & FARMYARD OVERLAPS",
            "body": "<strong>LOTION, BASKET, HOSE, and AGAIN</strong> line up across Row 1 to echo the famous thriller quote, while <strong>TRACTOR</strong> sits beside <strong>SHED</strong> to tempt a backyard/farm overlap! Every Row-1 tile belongs to a separate tier, and <strong>TRACTOR</strong> unlocks Purple alongside <strong>LOTION, PARCELLS, and PLOTZ</strong>.",
            "bullets": [
                "<strong>AGAIN, ANEW, ONCE MORE, OVER</strong> belong to Yellow (From the Top).",
                "<strong>BIRDBATH, HAMMOCK, HOSE, SHED</strong> belong to Green (Things Seen in a Yard).",
                "<strong>BALLOON, BASKET, BURNER, SANDBAGS</strong> belong to Blue (Parts of a Hot Air Balloon).",
                "<strong>LOTION, PARCELLS, PLOTZ, TRACTOR</strong> belong to Purple (Starting with Pieces of Land)."
            ],
            "warning": "Enjoy the Row-1 movie quote, then split LOTION, BASKET, HOSE, and AGAIN into four separate tiers!"
        }
    },
    "1384": {
        "difficulty": "3.7 / 5 (Row-1 Movie Quote Rainbow Herring)",
        "dynamic": "Smile at Row 1's playful 'Silence of the Lambs' lineup (LOTION, BASKET, HOSE, AGAIN)—it's a classic 4-color Rainbow Herring, and TRACTOR isn't grouped with the backyard items!",
        "nudges": [
            "Adverbs and phrases a conductor calls out when asking everyone to repeat from the start.",
            "Relaxing fixtures, storage, and watering gear you would spot in a residential backyard.",
            "Essential flight hardware, passenger gondola, and ballast on a lighter-than-air craft.",
            "Unrelated words whose opening letters spell out surveying or real-estate terms for sections of ground."
        ],
        "category_hints": {
            "yellow": "Words meaning to repeat an action one additional time from the beginning.",
            "green": "Everyday outdoor items found out on the lawn behind a house.",
            "blue": "Look upward: envelope, wicker gondola, propane flame unit, and mooring ballast.",
            "purple": "Slice the opening 3 to 6 letters off each word to uncover four synonyms for a piece of land."
        },
        "trap": {
            "title": "SILENCE OF THE LAMBS & FARMYARD OVERLAPS",
            "body": "<strong>LOTION, BASKET, HOSE, and AGAIN</strong> line up across Row 1 to echo the famous thriller quote, while <strong>TRACTOR</strong> sits beside <strong>SHED</strong> to tempt a backyard/farm overlap! Every Row-1 tile belongs to a separate tier, and <strong>TRACTOR</strong> unlocks Purple alongside <strong>LOTION, PARCELLS, and PLOTZ</strong>.",
            "bullets": [
                "<strong>AGAIN, ANEW, ONCE MORE, OVER</strong> belong to Yellow (From the Top).",
                "<strong>BIRDBATH, HAMMOCK, HOSE, SHED</strong> belong to Green (Things Seen in a Yard).",
                "<strong>BALLOON, BASKET, BURNER, SANDBAGS</strong> belong to Blue (Parts of a Hot Air Balloon).",
                "<strong>LOTION, PARCELLS, PLOTZ, TRACTOR</strong> belong to Purple (Starting with Pieces of Land)."
            ],
            "warning": "Enjoy the Row-1 movie quote, then split LOTION, BASKET, HOSE, and AGAIN into four separate tiers!"
        }
    },
    "2026-12-02": {
        "difficulty": "3.7 / 5 (Row-1 Movie Quote Rainbow Herring)",
        "dynamic": "Smile at Row 1's playful 'Silence of the Lambs' lineup (LOTION, BASKET, HOSE, AGAIN)—it's a classic 4-color Rainbow Herring, and TRACTOR isn't grouped with the backyard items!",
        "nudges": [
            "Adverbs and phrases a conductor calls out when asking everyone to repeat from the start.",
            "Relaxing fixtures, storage, and watering gear you would spot in a residential backyard.",
            "Essential flight hardware, passenger gondola, and ballast on a lighter-than-air craft.",
            "Unrelated words whose opening letters spell out surveying or real-estate terms for sections of ground."
        ],
        "category_hints": {
            "yellow": "Words meaning to repeat an action one additional time from the beginning.",
            "green": "Everyday outdoor items found out on the lawn behind a house.",
            "blue": "Look upward: envelope, wicker gondola, propane flame unit, and mooring ballast.",
            "purple": "Slice the opening 3 to 6 letters off each word to uncover four synonyms for a piece of land."
        },
        "trap": {
            "title": "SILENCE OF THE LAMBS & FARMYARD OVERLAPS",
            "body": "<strong>LOTION, BASKET, HOSE, and AGAIN</strong> line up across Row 1 to echo the famous thriller quote, while <strong>TRACTOR</strong> sits beside <strong>SHED</strong> to tempt a backyard/farm overlap! Every Row-1 tile belongs to a separate tier, and <strong>TRACTOR</strong> unlocks Purple alongside <strong>LOTION, PARCELLS, and PLOTZ</strong>.",
            "bullets": [
                "<strong>AGAIN, ANEW, ONCE MORE, OVER</strong> belong to Yellow (From the Top).",
                "<strong>BIRDBATH, HAMMOCK, HOSE, SHED</strong> belong to Green (Things Seen in a Yard).",
                "<strong>BALLOON, BASKET, BURNER, SANDBAGS</strong> belong to Blue (Parts of a Hot Air Balloon).",
                "<strong>LOTION, PARCELLS, PLOTZ, TRACTOR</strong> belong to Purple (Starting with Pieces of Land)."
            ],
            "warning": "Enjoy the Row-1 movie quote, then split LOTION, BASKET, HOSE, and AGAIN into four separate tiers!"
        }
    },
    "1269": {
        "difficulty": "3.8 / 5 (11-Initialism Overload & Gramogram Decoy)",
        "dynamic": "Take a second look at the 6-tile media overlap (TV, DVR, PC, TABLET, CD, LP) and the sneaky 'CD = seedy' sound-alike overlap beside NME, NV, QT, and XL!",
        "nudges": [
            "Everyday screens and computing devices plugged in around a household.",
            "Thin circular objects—large and tiny—that each have an opening right through the center.",
            "Read each tile's individual letters out loud one by one to hear a familiar English word.",
            "Short words and clipped syllables that precede 'TOWN' in famous U.S. city and district nicknames."
        ],
        "category_hints": {
            "yellow": "Living-room and home-office hardware used for watching shows or browsing online.",
            "green": "Focus on physical geometry rather than function: flat discs pierced in the middle.",
            "blue": "Say each letter name aloud (like Q-T or X-L) until four single English words emerge.",
            "purple": "Add 'TOWN' to the end of each tile to visit Boston, Chicago, Detroit, and Hollywood."
        },
        "trap": {
            "title": "HOME MEDIA & LETTER-SOUND OVERLAPS",
            "body": "<strong>CD and LP</strong> tempt a home-entertainment guess with <strong>TV and DVR</strong>, while reading <strong>CD</strong> aloud ('seedy') creates a fifth-tile overlap with the letter-sound group! Even better, <strong>NV, MO, and CHI</strong> tease state/city codes while <strong>SEQUIN &amp; TINSEL</strong> sparkle together. Locking <strong>CD, LP, SEQUIN, and WASHER</strong> by physical shape clears the whole board!",
            "bullets": [
                "<strong>DVR, PC, TABLET, TV</strong> belong to Yellow (Home Electronics).",
                "<strong>CD, LP, SEQUIN, WASHER</strong> belong to Green (Round Flat Things with a Hole in the Middle).",
                "<strong>NME, NV, QT, XL</strong> belong to Blue (Letters That Sound Like a Word).",
                "<strong>BEAN, CHI, MO, TINSEL</strong> belong to Purple (Words Before 'Town' in U.S. Geographic Nicknames)."
            ],
            "warning": "Hold off on grouping CD or LP with TV and DVR—check physical shapes first!"
        }
    },
    "1393": {
        "difficulty": "3.8 / 5 (11-Initialism Overload & Gramogram Decoy)",
        "dynamic": "Take a second look at the 6-tile media overlap (TV, DVR, PC, TABLET, CD, LP) and the sneaky 'CD = seedy' sound-alike overlap beside NME, NV, QT, and XL!",
        "nudges": [
            "Everyday screens and computing devices plugged in around a household.",
            "Thin circular objects—large and tiny—that each have an opening right through the center.",
            "Read each tile's individual letters out loud one by one to hear a familiar English word.",
            "Short words and clipped syllables that precede 'TOWN' in famous U.S. city and district nicknames."
        ],
        "category_hints": {
            "yellow": "Living-room and home-office hardware used for watching shows or browsing online.",
            "green": "Focus on physical geometry rather than function: flat discs pierced in the middle.",
            "blue": "Say each letter name aloud (like Q-T or X-L) until four single English words emerge.",
            "purple": "Add 'TOWN' to the end of each tile to visit Boston, Chicago, Detroit, and Hollywood."
        },
        "trap": {
            "title": "HOME MEDIA & LETTER-SOUND OVERLAPS",
            "body": "<strong>CD and LP</strong> tempt a home-entertainment guess with <strong>TV and DVR</strong>, while reading <strong>CD</strong> aloud ('seedy') creates a fifth-tile overlap with the letter-sound group! Even better, <strong>NV, MO, and CHI</strong> tease state/city codes while <strong>SEQUIN &amp; TINSEL</strong> sparkle together. Locking <strong>CD, LP, SEQUIN, and WASHER</strong> by physical shape clears the whole board!",
            "bullets": [
                "<strong>DVR, PC, TABLET, TV</strong> belong to Yellow (Home Electronics).",
                "<strong>CD, LP, SEQUIN, WASHER</strong> belong to Green (Round Flat Things with a Hole in the Middle).",
                "<strong>NME, NV, QT, XL</strong> belong to Blue (Letters That Sound Like a Word).",
                "<strong>BEAN, CHI, MO, TINSEL</strong> belong to Purple (Words Before 'Town' in U.S. Geographic Nicknames)."
            ],
            "warning": "Hold off on grouping CD or LP with TV and DVR—check physical shapes first!"
        }
    },
    "2026-12-01": {
        "difficulty": "3.8 / 5 (11-Initialism Overload & Gramogram Decoy)",
        "dynamic": "Take a second look at the 6-tile media overlap (TV, DVR, PC, TABLET, CD, LP) and the sneaky 'CD = seedy' sound-alike overlap beside NME, NV, QT, and XL!",
        "nudges": [
            "Everyday screens and computing devices plugged in around a household.",
            "Thin circular objects—large and tiny—that each have an opening right through the center.",
            "Read each tile's individual letters out loud one by one to hear a familiar English word.",
            "Short words and clipped syllables that precede 'TOWN' in famous U.S. city and district nicknames."
        ],
        "category_hints": {
            "yellow": "Living-room and home-office hardware used for watching shows or browsing online.",
            "green": "Focus on physical geometry rather than function: flat discs pierced in the middle.",
            "blue": "Say each letter name aloud (like Q-T or X-L) until four single English words emerge.",
            "purple": "Add 'TOWN' to the end of each tile to visit Boston, Chicago, Detroit, and Hollywood."
        },
        "trap": {
            "title": "HOME MEDIA & LETTER-SOUND OVERLAPS",
            "body": "<strong>CD and LP</strong> tempt a home-entertainment guess with <strong>TV and DVR</strong>, while reading <strong>CD</strong> aloud ('seedy') creates a fifth-tile overlap with the letter-sound group! Even better, <strong>NV, MO, and CHI</strong> tease state/city codes while <strong>SEQUIN &amp; TINSEL</strong> sparkle together. Locking <strong>CD, LP, SEQUIN, and WASHER</strong> by physical shape clears the whole board!",
            "bullets": [
                "<strong>DVR, PC, TABLET, TV</strong> belong to Yellow (Home Electronics).",
                "<strong>CD, LP, SEQUIN, WASHER</strong> belong to Green (Round Flat Things with a Hole in the Middle).",
                "<strong>NME, NV, QT, XL</strong> belong to Blue (Letters That Sound Like a Word).",
                "<strong>BEAN, CHI, MO, TINSEL</strong> belong to Purple (Words Before 'Town' in U.S. Geographic Nicknames)."
            ],
            "warning": "Hold off on grouping CD or LP with TV and DVR—check physical shapes first!"
        }
    },
    "1268": {
        "difficulty": "3.7 / 5 (3-Tier Birds Decoy & Masked Icons)",
        "dynamic": "Watch out for the 3-tier 'Birds & Wildlife' trap across SWAN, HAWK, ROBIN, and RACCOON, plus the cheeky 'Trash Panda' overlap pairing RACCOON with DUMPSTER!",
        "nudges": [
            "Commercial action verbs meaning to offer merchandise or clear inventory for sale.",
            "Familiar named sections folded inside a major metropolitan daily newspaper.",
            "Fictional heroes, outlaws, and nocturnal critters famous for a dark band across their eyes.",
            "Fill-in-the-blank words that all precede a four-letter verb meaning to plunge headfirst."
        ],
        "category_hints": {
            "yellow": "Verbs for pitching wares, clearing stock, or selling goods on the street.",
            "green": "Headings printed at the top of sections in The New York Times.",
            "blue": "Think Gotham's Boy Wonder, Old California's swordsman, highwaymen, and nocturnal ring-tailed mammals.",
            "purple": "Words that come right before 'DIVE' (oceans, concerts, graceful headers, and alleyways)."
        },
        "trap": {
            "title": "BIRDS & TRASH PANDA OVERLAPS",
            "body": "<strong>SWAN, HAWK, ROBIN, and RACCOON</strong> bait an immediate birds/animals submission, while <strong>RACCOON &amp; DUMPSTER</strong> tempt an urban 'trash panda' link! Instead, <strong>HAWK</strong> means Sell (Yellow), <strong>ROBIN &amp; RACCOON</strong> belong to They Have Eye Masks (Blue), and <strong>SWAN &amp; DUMPSTER</strong> belong to ___ Dive (Purple)!",
            "bullets": [
                "<strong>HAWK, MOVE, PEDDLE, VEND</strong> belong to Yellow (Sell).",
                "<strong>CITY, OPINION, SPORTS, STYLE</strong> belong to Green (Newspaper Sections).",
                "<strong>BANDIT, RACCOON, ROBIN, ZORRO</strong> belong to Blue (They Have Eye Masks).",
                "<strong>DUMPSTER, SCUBA, STAGE, SWAN</strong> belong to Purple (___ Dive)."
            ],
            "warning": "Do not group SWAN, HAWK, and ROBIN together as birds!"
        }
    },
    "1381": {
        "difficulty": "3.7 / 5 (3-Tier Birds Decoy & Masked Icons)",
        "dynamic": "Watch out for the 3-tier 'Birds & Wildlife' trap across SWAN, HAWK, ROBIN, and RACCOON, plus the cheeky 'Trash Panda' overlap pairing RACCOON with DUMPSTER!",
        "nudges": [
            "Commercial action verbs meaning to offer merchandise or clear inventory for sale.",
            "Familiar named sections folded inside a major metropolitan daily newspaper.",
            "Fictional heroes, outlaws, and nocturnal critters famous for a dark band across their eyes.",
            "Fill-in-the-blank words that all precede a four-letter verb meaning to plunge headfirst."
        ],
        "category_hints": {
            "yellow": "Verbs for pitching wares, clearing stock, or selling goods on the street.",
            "green": "Headings printed at the top of sections in The New York Times.",
            "blue": "Think Gotham's Boy Wonder, Old California's swordsman, highwaymen, and nocturnal ring-tailed mammals.",
            "purple": "Words that come right before 'DIVE' (oceans, concerts, graceful headers, and alleyways)."
        },
        "trap": {
            "title": "BIRDS & TRASH PANDA OVERLAPS",
            "body": "<strong>SWAN, HAWK, ROBIN, and RACCOON</strong> bait an immediate birds/animals submission, while <strong>RACCOON &amp; DUMPSTER</strong> tempt an urban 'trash panda' link! Instead, <strong>HAWK</strong> means Sell (Yellow), <strong>ROBIN &amp; RACCOON</strong> belong to They Have Eye Masks (Blue), and <strong>SWAN &amp; DUMPSTER</strong> belong to ___ Dive (Purple)!",
            "bullets": [
                "<strong>HAWK, MOVE, PEDDLE, VEND</strong> belong to Yellow (Sell).",
                "<strong>CITY, OPINION, SPORTS, STYLE</strong> belong to Green (Newspaper Sections).",
                "<strong>BANDIT, RACCOON, ROBIN, ZORRO</strong> belong to Blue (They Have Eye Masks).",
                "<strong>DUMPSTER, SCUBA, STAGE, SWAN</strong> belong to Purple (___ Dive)."
            ],
            "warning": "Do not group SWAN, HAWK, and ROBIN together as birds!"
        }
    },
    "2026-11-30": {
        "difficulty": "3.7 / 5 (3-Tier Birds Decoy & Masked Icons)",
        "dynamic": "Watch out for the 3-tier 'Birds & Wildlife' trap across SWAN, HAWK, ROBIN, and RACCOON, plus the cheeky 'Trash Panda' overlap pairing RACCOON with DUMPSTER!",
        "nudges": [
            "Commercial action verbs meaning to offer merchandise or clear inventory for sale.",
            "Familiar named sections folded inside a major metropolitan daily newspaper.",
            "Fictional heroes, outlaws, and nocturnal critters famous for a dark band across their eyes.",
            "Fill-in-the-blank words that all precede a four-letter verb meaning to plunge headfirst."
        ],
        "category_hints": {
            "yellow": "Verbs for pitching wares, clearing stock, or selling goods on the street.",
            "green": "Headings printed at the top of sections in The New York Times.",
            "blue": "Think Gotham's Boy Wonder, Old California's swordsman, highwaymen, and nocturnal ring-tailed mammals.",
            "purple": "Words that come right before 'DIVE' (oceans, concerts, graceful headers, and alleyways)."
        },
        "trap": {
            "title": "BIRDS & TRASH PANDA OVERLAPS",
            "body": "<strong>SWAN, HAWK, ROBIN, and RACCOON</strong> bait an immediate birds/animals submission, while <strong>RACCOON &amp; DUMPSTER</strong> tempt an urban 'trash panda' link! Instead, <strong>HAWK</strong> means Sell (Yellow), <strong>ROBIN &amp; RACCOON</strong> belong to They Have Eye Masks (Blue), and <strong>SWAN &amp; DUMPSTER</strong> belong to ___ Dive (Purple)!",
            "bullets": [
                "<strong>HAWK, MOVE, PEDDLE, VEND</strong> belong to Yellow (Sell).",
                "<strong>CITY, OPINION, SPORTS, STYLE</strong> belong to Green (Newspaper Sections).",
                "<strong>BANDIT, RACCOON, ROBIN, ZORRO</strong> belong to Blue (They Have Eye Masks).",
                "<strong>DUMPSTER, SCUBA, STAGE, SWAN</strong> belong to Purple (___ Dive)."
            ],
            "warning": "Do not group SWAN, HAWK, and ROBIN together as birds!"
        }
    },
    "1267": {
        "difficulty": "3.9 / 5 (Mythical Beasts Trap & Suffix Wordplay)",
        "dynamic": "Beware the Row-1 'Mythical Creatures & Animals' bait across MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL, plus cheeky overlaps across HILL/MOUNTAIN CLIMBER and BURPEE/BELCHER!",
        "nudges": [
            "Equipment-free calisthenics and floor-workout moves powered strictly by your own body.",
            "Old coins and paltry sums used in expressions meaning a tiny, negligible amount.",
            "Famous last names shared by four beloved prime-time animated TV households.",
            "Hidden suffix wordplay: the final 4 to 7 letters of each word spell a synonym for 'the central takeaway.'"
        ],
        "category_hints": {
            "yellow": "Sweaty gym-class or boot-camp moves requiring zero weights or machines.",
            "green": "Synonyms for an iota or tiny fraction of money ('not a red ___', 'a mere ___').",
            "blue": "Think Springfield, Quahog, Arlen, and a seaside burger shop.",
            "purple": "Look at the endings of these four long words to find four nouns meaning essence or main point."
        },
        "trap": {
            "title": "MYTHICAL BEASTS & ANIMALS",
            "body": "<strong>MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL</strong> tempt an instant creatures/folklore guess! However, <strong>GRIFFIN</strong> is a Cartoon Family Surname (Blue), <strong>BEAR CRAWL</strong> is a Bodyweight Exercise (Yellow), and both <strong>MANTICORE</strong> ('core') and <strong>ZOOLOGIST</strong> ('gist') belong to Ending in Words for the Main Idea (Purple)!",
            "bullets": [
                "<strong>BEAR CRAWL, BURPEE, CRUNCH, MOUNTAIN CLIMBER</strong> belong to Yellow (Bodyweight Exercises).",
                "<strong>CENT, FARTHING, PITTANCE, SOU</strong> belong to Green (Whit).",
                "<strong>BELCHER, GRIFFIN, HILL, SIMPSON</strong> belong to Blue (Cartoon Family Surnames).",
                "<strong>DEMEANING, DISAPPOINT, MANTICORE, ZOOLOGIST</strong> belong to Purple (Ending in Words for the Main Idea)."
            ],
            "warning": "Do not pair MANTICORE and GRIFFIN together as mythical monsters!"
        }
    },
    "1380": {
        "difficulty": "3.9 / 5 (Mythical Beasts Trap & Suffix Wordplay)",
        "dynamic": "Beware the Row-1 'Mythical Creatures & Animals' bait across MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL, plus cheeky overlaps across HILL/MOUNTAIN CLIMBER and BURPEE/BELCHER!",
        "nudges": [
            "Equipment-free calisthenics and floor-workout moves powered strictly by your own body.",
            "Old coins and paltry sums used in expressions meaning a tiny, negligible amount.",
            "Famous last names shared by four beloved prime-time animated TV households.",
            "Hidden suffix wordplay: the final 4 to 7 letters of each word spell a synonym for 'the central takeaway.'"
        ],
        "category_hints": {
            "yellow": "Sweaty gym-class or boot-camp moves requiring zero weights or machines.",
            "green": "Synonyms for an iota or tiny fraction of money ('not a red ___', 'a mere ___').",
            "blue": "Think Springfield, Quahog, Arlen, and a seaside burger shop.",
            "purple": "Look at the endings of these four long words to find four nouns meaning essence or main point."
        },
        "trap": {
            "title": "MYTHICAL BEASTS & ANIMALS",
            "body": "<strong>MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL</strong> tempt an instant creatures/folklore guess! However, <strong>GRIFFIN</strong> is a Cartoon Family Surname (Blue), <strong>BEAR CRAWL</strong> is a Bodyweight Exercise (Yellow), and both <strong>MANTICORE</strong> ('core') and <strong>ZOOLOGIST</strong> ('gist') belong to Ending in Words for the Main Idea (Purple)!",
            "bullets": [
                "<strong>BEAR CRAWL, BURPEE, CRUNCH, MOUNTAIN CLIMBER</strong> belong to Yellow (Bodyweight Exercises).",
                "<strong>CENT, FARTHING, PITTANCE, SOU</strong> belong to Green (Whit).",
                "<strong>BELCHER, GRIFFIN, HILL, SIMPSON</strong> belong to Blue (Cartoon Family Surnames).",
                "<strong>DEMEANING, DISAPPOINT, MANTICORE, ZOOLOGIST</strong> belong to Purple (Ending in Words for the Main Idea)."
            ],
            "warning": "Do not pair MANTICORE and GRIFFIN together as mythical monsters!"
        }
    },
    "2026-11-29": {
        "difficulty": "3.9 / 5 (Mythical Beasts Trap & Suffix Wordplay)",
        "dynamic": "Beware the Row-1 'Mythical Creatures & Animals' bait across MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL, plus cheeky overlaps across HILL/MOUNTAIN CLIMBER and BURPEE/BELCHER!",
        "nudges": [
            "Equipment-free calisthenics and floor-workout moves powered strictly by your own body.",
            "Old coins and paltry sums used in expressions meaning a tiny, negligible amount.",
            "Famous last names shared by four beloved prime-time animated TV households.",
            "Hidden suffix wordplay: the final 4 to 7 letters of each word spell a synonym for 'the central takeaway.'"
        ],
        "category_hints": {
            "yellow": "Sweaty gym-class or boot-camp moves requiring zero weights or machines.",
            "green": "Synonyms for an iota or tiny fraction of money ('not a red ___', 'a mere ___').",
            "blue": "Think Springfield, Quahog, Arlen, and a seaside burger shop.",
            "purple": "Look at the endings of these four long words to find four nouns meaning essence or main point."
        },
        "trap": {
            "title": "MYTHICAL BEASTS & ANIMALS",
            "body": "<strong>MANTICORE, GRIFFIN, ZOOLOGIST, and BEAR CRAWL</strong> tempt an instant creatures/folklore guess! However, <strong>GRIFFIN</strong> is a Cartoon Family Surname (Blue), <strong>BEAR CRAWL</strong> is a Bodyweight Exercise (Yellow), and both <strong>MANTICORE</strong> ('core') and <strong>ZOOLOGIST</strong> ('gist') belong to Ending in Words for the Main Idea (Purple)!",
            "bullets": [
                "<strong>BEAR CRAWL, BURPEE, CRUNCH, MOUNTAIN CLIMBER</strong> belong to Yellow (Bodyweight Exercises).",
                "<strong>CENT, FARTHING, PITTANCE, SOU</strong> belong to Green (Whit).",
                "<strong>BELCHER, GRIFFIN, HILL, SIMPSON</strong> belong to Blue (Cartoon Family Surnames).",
                "<strong>DEMEANING, DISAPPOINT, MANTICORE, ZOOLOGIST</strong> belong to Purple (Ending in Words for the Main Idea)."
            ],
            "warning": "Do not pair MANTICORE and GRIFFIN together as mythical monsters!"
        }
    },
    "1266": {
        "difficulty": "3.8 / 5 (Double 4-Word Sundae & Sewing Traps)",
        "dynamic": "Beware TWO simultaneous 4-word red herrings: the 'Ice Cream Sundae' bait (FUDGE, CHERRY, NUTS, BAR) and the 'Sewing & Mending' bait (HEM, DARN, SKIRT, PATCH)!",
        "nudges": [
            "Polite, family-friendly minced oaths exclaimed when you stub your toe or miss a putt.",
            "Words denoting the outer perimeter, margin, or boundary line of an object or area.",
            "Classic retro icons that spin side-by-side on the reels of a casino machine.",
            "Fill-in-the-blank compounds that all follow a four-letter word meaning spirit or deep feeling."
        ],
        "category_hints": {
            "yellow": "G-rated exclamations of mild annoyance ('Aw, ___!' or 'Oh, ___!').",
            "green": "Synonyms for an outer margin, brink, or perimeter.",
            "blue": "Traditional symbols you hope to line up three-in-a-row on a Vegas slot machine.",
            "purple": "Words that come right after 'SOUL' (think Southern cooking, romance, Motown, and jazz facial hair)."
        },
        "trap": {
            "title": "ICE CREAM SUNDAE & SEWING",
            "body": "Today plants TWO full 4-word traps! <strong>FUDGE, CHERRY, NUTS, and BAR</strong> look like sundae/candy treats, while <strong>HEM, DARN, SKIRT, and PATCH</strong> look like sewing terms. Instead, <strong>FUDGE, NUTS &amp; DARN</strong> are Mild Oaths (Yellow), <strong>HEM &amp; SKIRT</strong> mean Edge (Green), <strong>CHERRY &amp; BAR</strong> are Slot Machine Symbols (Blue), and <strong>PATCH</strong> completes Soul ___ (Purple)!",
            "bullets": [
                "<strong>BLAST, DARN, FUDGE, NUTS</strong> belong to Yellow (Mild Oaths).",
                "<strong>BORDER, HEM, RIM, SKIRT</strong> belong to Green (Edge).",
                "<strong>BAR, BELL, CHERRY, SEVEN</strong> belong to Blue (Symbols on a Slot Machine).",
                "<strong>FOOD, MATE, MUSIC, PATCH</strong> belong to Purple (Soul ___)."
            ],
            "warning": "Do not fall for either the Ice Cream Sundae group or the Sewing group!"
        }
    },
    "1379": {
        "difficulty": "3.8 / 5 (Double 4-Word Sundae & Sewing Traps)",
        "dynamic": "Beware TWO simultaneous 4-word red herrings: the 'Ice Cream Sundae' bait (FUDGE, CHERRY, NUTS, BAR) and the 'Sewing & Mending' bait (HEM, DARN, SKIRT, PATCH)!",
        "nudges": [
            "Polite, family-friendly minced oaths exclaimed when you stub your toe or miss a putt.",
            "Words denoting the outer perimeter, margin, or boundary line of an object or area.",
            "Classic retro icons that spin side-by-side on the reels of a casino machine.",
            "Fill-in-the-blank compounds that all follow a four-letter word meaning spirit or deep feeling."
        ],
        "category_hints": {
            "yellow": "G-rated exclamations of mild annoyance ('Aw, ___!' or 'Oh, ___!').",
            "green": "Synonyms for an outer margin, brink, or perimeter.",
            "blue": "Traditional symbols you hope to line up three-in-a-row on a Vegas slot machine.",
            "purple": "Words that come right after 'SOUL' (think Southern cooking, romance, Motown, and jazz facial hair)."
        },
        "trap": {
            "title": "ICE CREAM SUNDAE & SEWING",
            "body": "Today plants TWO full 4-word traps! <strong>FUDGE, CHERRY, NUTS, and BAR</strong> look like sundae/candy treats, while <strong>HEM, DARN, SKIRT, and PATCH</strong> look like sewing terms. Instead, <strong>FUDGE, NUTS &amp; DARN</strong> are Mild Oaths (Yellow), <strong>HEM &amp; SKIRT</strong> mean Edge (Green), <strong>CHERRY &amp; BAR</strong> are Slot Machine Symbols (Blue), and <strong>PATCH</strong> completes Soul ___ (Purple)!",
            "bullets": [
                "<strong>BLAST, DARN, FUDGE, NUTS</strong> belong to Yellow (Mild Oaths).",
                "<strong>BORDER, HEM, RIM, SKIRT</strong> belong to Green (Edge).",
                "<strong>BAR, BELL, CHERRY, SEVEN</strong> belong to Blue (Symbols on a Slot Machine).",
                "<strong>FOOD, MATE, MUSIC, PATCH</strong> belong to Purple (Soul ___)."
            ],
            "warning": "Do not fall for either the Ice Cream Sundae group or the Sewing group!"
        }
    },
    "2026-11-28": {
        "difficulty": "3.8 / 5 (Double 4-Word Sundae & Sewing Traps)",
        "dynamic": "Beware TWO simultaneous 4-word red herrings: the 'Ice Cream Sundae' bait (FUDGE, CHERRY, NUTS, BAR) and the 'Sewing & Mending' bait (HEM, DARN, SKIRT, PATCH)!",
        "nudges": [
            "Polite, family-friendly minced oaths exclaimed when you stub your toe or miss a putt.",
            "Words denoting the outer perimeter, margin, or boundary line of an object or area.",
            "Classic retro icons that spin side-by-side on the reels of a casino machine.",
            "Fill-in-the-blank compounds that all follow a four-letter word meaning spirit or deep feeling."
        ],
        "category_hints": {
            "yellow": "G-rated exclamations of mild annoyance ('Aw, ___!' or 'Oh, ___!').",
            "green": "Synonyms for an outer margin, brink, or perimeter.",
            "blue": "Traditional symbols you hope to line up three-in-a-row on a Vegas slot machine.",
            "purple": "Words that come right after 'SOUL' (think Southern cooking, romance, Motown, and jazz facial hair)."
        },
        "trap": {
            "title": "ICE CREAM SUNDAE & SEWING",
            "body": "Today plants TWO full 4-word traps! <strong>FUDGE, CHERRY, NUTS, and BAR</strong> look like sundae/candy treats, while <strong>HEM, DARN, SKIRT, and PATCH</strong> look like sewing terms. Instead, <strong>FUDGE, NUTS &amp; DARN</strong> are Mild Oaths (Yellow), <strong>HEM &amp; SKIRT</strong> mean Edge (Green), <strong>CHERRY &amp; BAR</strong> are Slot Machine Symbols (Blue), and <strong>PATCH</strong> completes Soul ___ (Purple)!",
            "bullets": [
                "<strong>BLAST, DARN, FUDGE, NUTS</strong> belong to Yellow (Mild Oaths).",
                "<strong>BORDER, HEM, RIM, SKIRT</strong> belong to Green (Edge).",
                "<strong>BAR, BELL, CHERRY, SEVEN</strong> belong to Blue (Symbols on a Slot Machine).",
                "<strong>FOOD, MATE, MUSIC, PATCH</strong> belong to Purple (Soul ___)."
            ],
            "warning": "Do not fall for either the Ice Cream Sundae group or the Sewing group!"
        }
    },
    "1265": {
        "difficulty": "3.9 / 5 (4-Word Royalty Trap & Meta Purple)",
        "dynamic": "Beware the massive 4-word 'Royalty' decoy across QUEEN, PRINCE, MONARCH, and ROYALTY, plus the post-Thanksgiving holiday bait across MISTLETOE, KISS, and VIXEN!",
        "nudges": [
            "Gentle verbs meaning to barely make contact or glide softly across a surface.",
            "Specific biological terms for adult female members of various animal species.",
            "Hidden suffix wordplay: inspect the final 3 to 4 letters of each word for parts of your foot.",
            "A meta Connections theme: people, idioms, and traditions famously linked to the color purple."
        ],
        "category_hints": {
            "yellow": "Light, fleeting physical contact (e.g., skimming water or barely scraping past an edge).",
            "green": "Words denoting female animals (including foxes, peafowl, big cats, and unspayed domestic cats/bees).",
            "blue": "Unrelated nouns whose closing letters spell out four parts of a human foot (sole, toe, arch, heel).",
            "purple": "Cultural icons, literary phrases, and historical symbols synonymous with the color purple."
        },
        "trap": {
            "title": "ROYALTY & HOLIDAY DECOYS",
            "body": "<strong>QUEEN, PRINCE, MONARCH, and ROYALTY</strong> form an irresistible 4-word royal titles trap! However, <strong>QUEEN</strong> belongs to Female Animals (Green), <strong>MONARCH</strong> ends in 'arch' for Parts of the Foot (Blue), and only <strong>PRINCE &amp; ROYALTY</strong> belong in Purple. Meanwhile, <strong>MISTLETOE, KISS, and VIXEN</strong> split across Blue, Yellow, and Green!",
            "bullets": [
                "<strong>BRUSH, GRAZE, KISS, SKIM</strong> belong to Yellow (Touch Lightly).",
                "<strong>LEOPARDESS, PEAHEN, QUEEN, VIXEN</strong> belong to Green (Female Animals).",
                "<strong>CAMISOLE, MISTLETOE, MONARCH, PINWHEEL</strong> belong to Blue (Ending in Parts of the Foot).",
                "<strong>ALICE WALKER, FLOWERY LANGUAGE, PRINCE, ROYALTY</strong> belong to Purple (Associated with the Color Purple)."
            ],
            "warning": "Do not group QUEEN, PRINCE, MONARCH, and ROYALTY together!"
        }
    },
    "1383": {
        "difficulty": "3.9 / 5 (4-Word Royalty Trap & Meta Purple)",
        "dynamic": "Beware the massive 4-word 'Royalty' decoy across QUEEN, PRINCE, MONARCH, and ROYALTY, plus the post-Thanksgiving holiday bait across MISTLETOE, KISS, and VIXEN!",
        "nudges": [
            "Gentle verbs meaning to barely make contact or glide softly across a surface.",
            "Specific biological terms for adult female members of various animal species.",
            "Hidden suffix wordplay: inspect the final 3 to 4 letters of each word for parts of your foot.",
            "A meta Connections theme: people, idioms, and traditions famously linked to the color purple."
        ],
        "category_hints": {
            "yellow": "Light, fleeting physical contact (e.g., skimming water or barely scraping past an edge).",
            "green": "Words denoting female animals (including foxes, peafowl, big cats, and unspayed domestic cats/bees).",
            "blue": "Unrelated nouns whose closing letters spell out four parts of a human foot (sole, toe, arch, heel).",
            "purple": "Cultural icons, literary phrases, and historical symbols synonymous with the color purple."
        },
        "trap": {
            "title": "ROYALTY & HOLIDAY DECOYS",
            "body": "<strong>QUEEN, PRINCE, MONARCH, and ROYALTY</strong> form an irresistible 4-word royal titles trap! However, <strong>QUEEN</strong> belongs to Female Animals (Green), <strong>MONARCH</strong> ends in 'arch' for Parts of the Foot (Blue), and only <strong>PRINCE &amp; ROYALTY</strong> belong in Purple. Meanwhile, <strong>MISTLETOE, KISS, and VIXEN</strong> split across Blue, Yellow, and Green!",
            "bullets": [
                "<strong>BRUSH, GRAZE, KISS, SKIM</strong> belong to Yellow (Touch Lightly).",
                "<strong>LEOPARDESS, PEAHEN, QUEEN, VIXEN</strong> belong to Green (Female Animals).",
                "<strong>CAMISOLE, MISTLETOE, MONARCH, PINWHEEL</strong> belong to Blue (Ending in Parts of the Foot).",
                "<strong>ALICE WALKER, FLOWERY LANGUAGE, PRINCE, ROYALTY</strong> belong to Purple (Associated with the Color Purple)."
            ],
            "warning": "Do not group QUEEN, PRINCE, MONARCH, and ROYALTY together!"
        }
    },
    "2026-11-27": {
        "difficulty": "3.9 / 5 (4-Word Royalty Trap & Meta Purple)",
        "dynamic": "Beware the massive 4-word 'Royalty' decoy across QUEEN, PRINCE, MONARCH, and ROYALTY, plus the post-Thanksgiving holiday bait across MISTLETOE, KISS, and VIXEN!",
        "nudges": [
            "Gentle verbs meaning to barely make contact or glide softly across a surface.",
            "Specific biological terms for adult female members of various animal species.",
            "Hidden suffix wordplay: inspect the final 3 to 4 letters of each word for parts of your foot.",
            "A meta Connections theme: people, idioms, and traditions famously linked to the color purple."
        ],
        "category_hints": {
            "yellow": "Light, fleeting physical contact (e.g., skimming water or barely scraping past an edge).",
            "green": "Words denoting female animals (including foxes, peafowl, big cats, and unspayed domestic cats/bees).",
            "blue": "Unrelated nouns whose closing letters spell out four parts of a human foot (sole, toe, arch, heel).",
            "purple": "Cultural icons, literary phrases, and historical symbols synonymous with the color purple."
        },
        "trap": {
            "title": "ROYALTY & HOLIDAY DECOYS",
            "body": "<strong>QUEEN, PRINCE, MONARCH, and ROYALTY</strong> form an irresistible 4-word royal titles trap! However, <strong>QUEEN</strong> belongs to Female Animals (Green), <strong>MONARCH</strong> ends in 'arch' for Parts of the Foot (Blue), and only <strong>PRINCE &amp; ROYALTY</strong> belong in Purple. Meanwhile, <strong>MISTLETOE, KISS, and VIXEN</strong> split across Blue, Yellow, and Green!",
            "bullets": [
                "<strong>BRUSH, GRAZE, KISS, SKIM</strong> belong to Yellow (Touch Lightly).",
                "<strong>LEOPARDESS, PEAHEN, QUEEN, VIXEN</strong> belong to Green (Female Animals).",
                "<strong>CAMISOLE, MISTLETOE, MONARCH, PINWHEEL</strong> belong to Blue (Ending in Parts of the Foot).",
                "<strong>ALICE WALKER, FLOWERY LANGUAGE, PRINCE, ROYALTY</strong> belong to Purple (Associated with the Color Purple)."
            ],
            "warning": "Do not group QUEEN, PRINCE, MONARCH, and ROYALTY together!"
        }
    },
    "1264": {
        "difficulty": "3.5 / 5 (Clever 5th-Word Decoy & Pop-Culture Blue)",
        "dynamic": "Watch out for the 5th-word 'Pop' decoy (BUBBLEGUM), the 'Vehicle Stunts' overlap (WHEELIE & DONUTS), and the 'Makeup Bag' pair (BLUSH & COMPACT)!",
        "nudges": [
            "Soft, rosy, and vibrant hues spanning the pink color spectrum.",
            "Automobile styles, roof designs, drivetrains, and transmission types.",
            "Signature favorite beverages, snacks, and hobbies of Springfield's most famous cartoon dad.",
            "Four celebratory, edible, romantic, and acrobatic things that all share the verb 'pop.'"
        ],
        "category_hints": {
            "yellow": "Distinct shades of pink you might see in a paint swatch book or crayon box.",
            "green": "Common car categories and transmission styles you'd filter by at a dealership.",
            "blue": "Homer Simpson's four greatest loves in life (Duff, Pin Pals, pink frosting, and the couch).",
            "purple": "Phrases and objects paired with the verb 'pop' (champagne, kernels, a proposal, and a bike trick)."
        },
        "trap": {
            "title": "BUBBLEGUM, CAR STUNTS & COSMETICS",
            "body": "<strong>BUBBLEGUM</strong> is a sneaky 5th-word decoy for Things That Are Popped (Purple), while <strong>WHEELIE &amp; DONUTS</strong> look like car stunts and <strong>BLUSH &amp; COMPACT</strong> look like makeup! Instead, <strong>BUBBLEGUM &amp; BLUSH</strong> are Shades of Pink (Yellow), <strong>COMPACT</strong> is a Kind of Car (Green), <strong>DONUTS</strong> belongs with Homer Simpson (Blue), and <strong>WHEELIE</strong> belongs in Purple.",
            "bullets": [
                "<strong>BLUSH, BUBBLEGUM, CARNATION, CORAL</strong> belong to Yellow (Shades of Pink).",
                "<strong>COMPACT, CONVERTIBLE, HYBRID, MANUAL</strong> belong to Green (Kinds of Cars).",
                "<strong>BEER, BOWLING, DONUTS, TELEVISION</strong> belong to Blue (Things Homer Simpson Likes).",
                "<strong>BOTTLE OF CHAMPAGNE, POPCORN, THE QUESTION, WHEELIE</strong> belong to Purple (Things That Are Popped)."
            ],
            "warning": "Do not put BUBBLEGUM in Purple or group WHEELIE and DONUTS as car tricks!"
        }
    },
    "1382": {
        "difficulty": "3.5 / 5 (Clever 5th-Word Decoy & Pop-Culture Blue)",
        "dynamic": "Watch out for the 5th-word 'Pop' decoy (BUBBLEGUM), the 'Vehicle Stunts' overlap (WHEELIE & DONUTS), and the 'Makeup Bag' pair (BLUSH & COMPACT)!",
        "nudges": [
            "Soft, rosy, and vibrant hues spanning the pink color spectrum.",
            "Automobile styles, roof designs, drivetrains, and transmission types.",
            "Signature favorite beverages, snacks, and hobbies of Springfield's most famous cartoon dad.",
            "Four celebratory, edible, romantic, and acrobatic things that all share the verb 'pop.'"
        ],
        "category_hints": {
            "yellow": "Distinct shades of pink you might see in a paint swatch book or crayon box.",
            "green": "Common car categories and transmission styles you'd filter by at a dealership.",
            "blue": "Homer Simpson's four greatest loves in life (Duff, Pin Pals, pink frosting, and the couch).",
            "purple": "Phrases and objects paired with the verb 'pop' (champagne, kernels, a proposal, and a bike trick)."
        },
        "trap": {
            "title": "BUBBLEGUM, CAR STUNTS & COSMETICS",
            "body": "<strong>BUBBLEGUM</strong> is a sneaky 5th-word decoy for Things That Are Popped (Purple), while <strong>WHEELIE &amp; DONUTS</strong> look like car stunts and <strong>BLUSH &amp; COMPACT</strong> look like makeup! Instead, <strong>BUBBLEGUM &amp; BLUSH</strong> are Shades of Pink (Yellow), <strong>COMPACT</strong> is a Kind of Car (Green), <strong>DONUTS</strong> belongs with Homer Simpson (Blue), and <strong>WHEELIE</strong> belongs in Purple.",
            "bullets": [
                "<strong>BLUSH, BUBBLEGUM, CARNATION, CORAL</strong> belong to Yellow (Shades of Pink).",
                "<strong>COMPACT, CONVERTIBLE, HYBRID, MANUAL</strong> belong to Green (Kinds of Cars).",
                "<strong>BEER, BOWLING, DONUTS, TELEVISION</strong> belong to Blue (Things Homer Simpson Likes).",
                "<strong>BOTTLE OF CHAMPAGNE, POPCORN, THE QUESTION, WHEELIE</strong> belong to Purple (Things That Are Popped)."
            ],
            "warning": "Do not put BUBBLEGUM in Purple or group WHEELIE and DONUTS as car tricks!"
        }
    },
    "2026-11-26": {
        "difficulty": "3.5 / 5 (Clever 5th-Word Decoy & Pop-Culture Blue)",
        "dynamic": "Watch out for the 5th-word 'Pop' decoy (BUBBLEGUM), the 'Vehicle Stunts' overlap (WHEELIE & DONUTS), and the 'Makeup Bag' pair (BLUSH & COMPACT)!",
        "nudges": [
            "Soft, rosy, and vibrant hues spanning the pink color spectrum.",
            "Automobile styles, roof designs, drivetrains, and transmission types.",
            "Signature favorite beverages, snacks, and hobbies of Springfield's most famous cartoon dad.",
            "Four celebratory, edible, romantic, and acrobatic things that all share the verb 'pop.'"
        ],
        "category_hints": {
            "yellow": "Distinct shades of pink you might see in a paint swatch book or crayon box.",
            "green": "Common car categories and transmission styles you'd filter by at a dealership.",
            "blue": "Homer Simpson's four greatest loves in life (Duff, Pin Pals, pink frosting, and the couch).",
            "purple": "Phrases and objects paired with the verb 'pop' (champagne, kernels, a proposal, and a bike trick)."
        },
        "trap": {
            "title": "BUBBLEGUM, CAR STUNTS & COSMETICS",
            "body": "<strong>BUBBLEGUM</strong> is a sneaky 5th-word decoy for Things That Are Popped (Purple), while <strong>WHEELIE &amp; DONUTS</strong> look like car stunts and <strong>BLUSH &amp; COMPACT</strong> look like makeup! Instead, <strong>BUBBLEGUM &amp; BLUSH</strong> are Shades of Pink (Yellow), <strong>COMPACT</strong> is a Kind of Car (Green), <strong>DONUTS</strong> belongs with Homer Simpson (Blue), and <strong>WHEELIE</strong> belongs in Purple.",
            "bullets": [
                "<strong>BLUSH, BUBBLEGUM, CARNATION, CORAL</strong> belong to Yellow (Shades of Pink).",
                "<strong>COMPACT, CONVERTIBLE, HYBRID, MANUAL</strong> belong to Green (Kinds of Cars).",
                "<strong>BEER, BOWLING, DONUTS, TELEVISION</strong> belong to Blue (Things Homer Simpson Likes).",
                "<strong>BOTTLE OF CHAMPAGNE, POPCORN, THE QUESTION, WHEELIE</strong> belong to Purple (Things That Are Popped)."
            ],
            "warning": "Do not put BUBBLEGUM in Purple or group WHEELIE and DONUTS as car tricks!"
        }
    },
    "1263": {
        "difficulty": "3.8 / 5 (Clever Skatepark Decoy & Truncated Dog Breeds)",
        "dynamic": "Watch out for the enticing 'Skateboarding' decoy across HALF-PIPE, RAMP, and OLLIE, plus the 'Math & Geometry' overlap across MEDIAN, PARABOLA, and DIMENSIONS!",
        "nudges": [
            "Structural lanes, dividers, and paved strips that make up a multi-lane interstate highway.",
            "Everyday objects, geometric curves, and ramps that all form a distinctive rounded 'U' shape.",
            "Key product specs, measurements, and construction terms printed on a floor rug tag.",
            "Clever letter-drop wordplay: add a single consonant to the front of each word to reveal a famous dog breed."
        ],
        "category_hints": {
            "yellow": "Standard sections of a modern freeway where cars merge, cruise, divide, or pull over in emergencies.",
            "green": "Items and mathematical curves recognizable by their sweeping 'U' contour.",
            "blue": "Attributes you filter by when shopping for an area rug (size, fiber, thickness, and construction).",
            "purple": "Four popular dog breeds that have each lost their opening letter (B, D, C, and P)."
        },
        "trap": {
            "title": "SKATEBOARDING & GEOMETRY",
            "body": "<strong>HALF-PIPE, RAMP, and OLLIE</strong> immediately scream skateboarding, while <strong>MEDIAN, PARABOLA, and DIMENSIONS</strong> tempt a math class grouping! However, <strong>HALF-PIPE</strong> and <strong>PARABOLA</strong> are U-Shaped Things (Green), <strong>RAMP</strong> and <strong>MEDIAN</strong> are Parts of a Freeway (Yellow), <strong>DIMENSIONS</strong> belongs to Rug Specifications (Blue), and <strong>OLLIE</strong> is 'Collie' minus the C (Purple).",
            "bullets": [
                "<strong>LANE, MEDIAN, RAMP, SHOULDER</strong> belong to Yellow (Parts of a Freeway).",
                "<strong>HALF-PIPE, HORSESHOE, NECK PILLOW, PARABOLA</strong> belong to Green (U-Shaped Things).",
                "<strong>DIMENSIONS, MATERIAL, PILE, WEAVE</strong> belong to Blue (Rug Specifications).",
                "<strong>EAGLE, OBERMAN, OLLIE, OODLE</strong> belong to Purple (Dog Breeds Minus First Letter)."
            ],
            "warning": "Do not burn a guess trying to force a skateboarding or math category!"
        }
    },
    "1372": {
        "difficulty": "3.8 / 5 (Clever Skatepark Decoy & Truncated Dog Breeds)",
        "dynamic": "Watch out for the enticing 'Skateboarding' decoy across HALF-PIPE, RAMP, and OLLIE, plus the 'Math & Geometry' overlap across MEDIAN, PARABOLA, and DIMENSIONS!",
        "nudges": [
            "Structural lanes, dividers, and paved strips that make up a multi-lane interstate highway.",
            "Everyday objects, geometric curves, and ramps that all form a distinctive rounded 'U' shape.",
            "Key product specs, measurements, and construction terms printed on a floor rug tag.",
            "Clever letter-drop wordplay: add a single consonant to the front of each word to reveal a famous dog breed."
        ],
        "category_hints": {
            "yellow": "Standard sections of a modern freeway where cars merge, cruise, divide, or pull over in emergencies.",
            "green": "Items and mathematical curves recognizable by their sweeping 'U' contour.",
            "blue": "Attributes you filter by when shopping for an area rug (size, fiber, thickness, and construction).",
            "purple": "Four popular dog breeds that have each lost their opening letter (B, D, C, and P)."
        },
        "trap": {
            "title": "SKATEBOARDING & GEOMETRY",
            "body": "<strong>HALF-PIPE, RAMP, and OLLIE</strong> immediately scream skateboarding, while <strong>MEDIAN, PARABOLA, and DIMENSIONS</strong> tempt a math class grouping! However, <strong>HALF-PIPE</strong> and <strong>PARABOLA</strong> are U-Shaped Things (Green), <strong>RAMP</strong> and <strong>MEDIAN</strong> are Parts of a Freeway (Yellow), <strong>DIMENSIONS</strong> belongs to Rug Specifications (Blue), and <strong>OLLIE</strong> is 'Collie' minus the C (Purple).",
            "bullets": [
                "<strong>LANE, MEDIAN, RAMP, SHOULDER</strong> belong to Yellow (Parts of a Freeway).",
                "<strong>HALF-PIPE, HORSESHOE, NECK PILLOW, PARABOLA</strong> belong to Green (U-Shaped Things).",
                "<strong>DIMENSIONS, MATERIAL, PILE, WEAVE</strong> belong to Blue (Rug Specifications).",
                "<strong>EAGLE, OBERMAN, OLLIE, OODLE</strong> belong to Purple (Dog Breeds Minus First Letter)."
            ],
            "warning": "Do not burn a guess trying to force a skateboarding or math category!"
        }
    },
    "2026-11-25": {
        "difficulty": "3.8 / 5 (Clever Skatepark Decoy & Truncated Dog Breeds)",
        "dynamic": "Watch out for the enticing 'Skateboarding' decoy across HALF-PIPE, RAMP, and OLLIE, plus the 'Math & Geometry' overlap across MEDIAN, PARABOLA, and DIMENSIONS!",
        "nudges": [
            "Structural lanes, dividers, and paved strips that make up a multi-lane interstate highway.",
            "Everyday objects, geometric curves, and ramps that all form a distinctive rounded 'U' shape.",
            "Key product specs, measurements, and construction terms printed on a floor rug tag.",
            "Clever letter-drop wordplay: add a single consonant to the front of each word to reveal a famous dog breed."
        ],
        "category_hints": {
            "yellow": "Standard sections of a modern freeway where cars merge, cruise, divide, or pull over in emergencies.",
            "green": "Items and mathematical curves recognizable by their sweeping 'U' contour.",
            "blue": "Attributes you filter by when shopping for an area rug (size, fiber, thickness, and construction).",
            "purple": "Four popular dog breeds that have each lost their opening letter (B, D, C, and P)."
        },
        "trap": {
            "title": "SKATEBOARDING & GEOMETRY",
            "body": "<strong>HALF-PIPE, RAMP, and OLLIE</strong> immediately scream skateboarding, while <strong>MEDIAN, PARABOLA, and DIMENSIONS</strong> tempt a math class grouping! However, <strong>HALF-PIPE</strong> and <strong>PARABOLA</strong> are U-Shaped Things (Green), <strong>RAMP</strong> and <strong>MEDIAN</strong> are Parts of a Freeway (Yellow), <strong>DIMENSIONS</strong> belongs to Rug Specifications (Blue), and <strong>OLLIE</strong> is 'Collie' minus the C (Purple).",
            "bullets": [
                "<strong>LANE, MEDIAN, RAMP, SHOULDER</strong> belong to Yellow (Parts of a Freeway).",
                "<strong>HALF-PIPE, HORSESHOE, NECK PILLOW, PARABOLA</strong> belong to Green (U-Shaped Things).",
                "<strong>DIMENSIONS, MATERIAL, PILE, WEAVE</strong> belong to Blue (Rug Specifications).",
                "<strong>EAGLE, OBERMAN, OLLIE, OODLE</strong> belong to Purple (Dog Breeds Minus First Letter)."
            ],
            "warning": "Do not burn a guess trying to force a skateboarding or math category!"
        }
    },
    "1262": {
        "difficulty": "3.6 / 5 (Deceptive Instrument Decoy & Things with Slides)",
        "dynamic": "Watch out for the tempting 'Musical Instruments & Expanding Air Pumps' trap across ACCORDION, TROMBONE, FIREPLACE BELLOWS, and PAPER FAN, plus the scientific overlap between MICROSCOPE and AMINO ACID!",
        "nudges": [
            "Colloquial verbs describing steep, sudden downward spirals in value, performance, or popularity.",
            "Everyday objects and apparatuses defined by their distinctive concertina-style pleated folds.",
            "Physical objects, musical brass, and presentation decks that all prominently incorporate a 'slide.'",
            "Vastly different entities across biology, commerce, hardware, and geography that famously form chains."
        ],
        "category_hints": {
            "yellow": "Verbs meaning to plunge, plummet, or crash (e.g., when market stocks or movie ratings tumble).",
            "green": "Items featuring pleated, accordion-style folding paper, fabric, or leather that expand and contract.",
            "blue": "Things that feature or require a 'slide' (think playground fun, laboratory optics, brass glissandos, or business pitches).",
            "purple": "Things that link or connect into 'chains' (proteins, retail mega-stores, iron loops, and mountain ranges)."
        },
        "trap": {
            "title": "EXPANDING AIR & MUSICAL INSTRUMENTS",
            "body": "<strong>ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE</strong> tempt an immediate grouping of musical instruments and air-pumping mechanisms! However, <strong>TROMBONE</strong> belongs to Things with Slides (Blue), while <strong>ACCORDION, FIREPLACE BELLOWS, and PAPER FAN</strong> belong to Things with Pleated Folds (Green) alongside <strong>CUPCAKE LINER</strong>.",
            "bullets": [
                "<strong>BOTTOM OUT, CRATER, NOSEDIVE, TANK</strong> belong to Yellow (Drop Dramatically).",
                "<strong>ACCORDION, CUPCAKE LINER, FIREPLACE BELLOWS, PAPER FAN</strong> belong to Green (Things with Pleated Folds).",
                "<strong>MICROSCOPE, PLAYGROUND, POWERPOINT DECK, TROMBONE</strong> belong to Blue (Things with Slides).",
                "<strong>AMINO ACID, BIG BOX STORE, LINK, MOUNTAIN</strong> belong to Purple (Things That Form Chains)."
            ],
            "warning": "Do not burn a guess pairing accordion and trombone together as instruments!"
        }
    },
    "1374": {
        "difficulty": "3.6 / 5 (Deceptive Instrument Decoy & Things with Slides)",
        "dynamic": "Watch out for the tempting 'Musical Instruments & Expanding Air Pumps' trap across ACCORDION, TROMBONE, FIREPLACE BELLOWS, and PAPER FAN, plus the scientific overlap between MICROSCOPE and AMINO ACID!",
        "nudges": [
            "Colloquial verbs describing steep, sudden downward spirals in value, performance, or popularity.",
            "Everyday objects and apparatuses defined by their distinctive concertina-style pleated folds.",
            "Physical objects, musical brass, and presentation decks that all prominently incorporate a 'slide.'",
            "Vastly different entities across biology, commerce, hardware, and geography that famously form chains."
        ],
        "category_hints": {
            "yellow": "Verbs meaning to plunge, plummet, or crash (e.g., when market stocks or movie ratings tumble).",
            "green": "Items featuring pleated, accordion-style folding paper, fabric, or leather that expand and contract.",
            "blue": "Things that feature or require a 'slide' (think playground fun, laboratory optics, brass glissandos, or business pitches).",
            "purple": "Things that link or connect into 'chains' (proteins, retail mega-stores, iron loops, and mountain ranges)."
        },
        "trap": {
            "title": "EXPANDING AIR & MUSICAL INSTRUMENTS",
            "body": "<strong>ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE</strong> tempt an immediate grouping of musical instruments and air-pumping mechanisms! However, <strong>TROMBONE</strong> belongs to Things with Slides (Blue), while <strong>ACCORDION, FIREPLACE BELLOWS, and PAPER FAN</strong> belong to Things with Pleated Folds (Green) alongside <strong>CUPCAKE LINER</strong>.",
            "bullets": [
                "<strong>BOTTOM OUT, CRATER, NOSEDIVE, TANK</strong> belong to Yellow (Drop Dramatically).",
                "<strong>ACCORDION, CUPCAKE LINER, FIREPLACE BELLOWS, PAPER FAN</strong> belong to Green (Things with Pleated Folds).",
                "<strong>MICROSCOPE, PLAYGROUND, POWERPOINT DECK, TROMBONE</strong> belong to Blue (Things with Slides).",
                "<strong>AMINO ACID, BIG BOX STORE, LINK, MOUNTAIN</strong> belong to Purple (Things That Form Chains)."
            ],
            "warning": "Do not burn a guess pairing accordion and trombone together as instruments!"
        }
    },
    "2026-11-24": {
        "difficulty": "3.6 / 5 (Deceptive Instrument Decoy & Things with Slides)",
        "dynamic": "Watch out for the tempting 'Musical Instruments & Expanding Air Pumps' trap across ACCORDION, TROMBONE, FIREPLACE BELLOWS, and PAPER FAN, plus the scientific overlap between MICROSCOPE and AMINO ACID!",
        "nudges": [
            "Colloquial verbs describing steep, sudden downward spirals in value, performance, or popularity.",
            "Everyday objects and apparatuses defined by their distinctive concertina-style pleated folds.",
            "Physical objects, musical brass, and presentation decks that all prominently incorporate a 'slide.'",
            "Vastly different entities across biology, commerce, hardware, and geography that famously form chains."
        ],
        "category_hints": {
            "yellow": "Verbs meaning to plunge, plummet, or crash (e.g., when market stocks or movie ratings tumble).",
            "green": "Items featuring pleated, accordion-style folding paper, fabric, or leather that expand and contract.",
            "blue": "Things that feature or require a 'slide' (think playground fun, laboratory optics, brass glissandos, or business pitches).",
            "purple": "Things that link or connect into 'chains' (proteins, retail mega-stores, iron loops, and mountain ranges)."
        },
        "trap": {
            "title": "EXPANDING AIR & MUSICAL INSTRUMENTS",
            "body": "<strong>ACCORDION, FIREPLACE BELLOWS, PAPER FAN, and TROMBONE</strong> tempt an immediate grouping of musical instruments and air-pumping mechanisms! However, <strong>TROMBONE</strong> belongs to Things with Slides (Blue), while <strong>ACCORDION, FIREPLACE BELLOWS, and PAPER FAN</strong> belong to Things with Pleated Folds (Green) alongside <strong>CUPCAKE LINER</strong>.",
            "bullets": [
                "<strong>BOTTOM OUT, CRATER, NOSEDIVE, TANK</strong> belong to Yellow (Drop Dramatically).",
                "<strong>ACCORDION, CUPCAKE LINER, FIREPLACE BELLOWS, PAPER FAN</strong> belong to Green (Things with Pleated Folds).",
                "<strong>MICROSCOPE, PLAYGROUND, POWERPOINT DECK, TROMBONE</strong> belong to Blue (Things with Slides).",
                "<strong>AMINO ACID, BIG BOX STORE, LINK, MOUNTAIN</strong> belong to Purple (Things That Form Chains)."
            ],
            "warning": "Do not burn a guess pairing accordion and trombone together as instruments!"
        }
    },
    "1261": {
        "difficulty": "3.7 / 5 (Clever Greek Letters Decoy & Baby Animals Prefix)",
        "dynamic": "Beware the enticing 4-word 'Greek Alphabet Letters' trap across ETA, IOTA, LAMBDA, and NU, which baits solvers away from all four true categories!",
        "nudges": [
            "Words describing a tiny, minute, or microscopic quantity or crumb.",
            "Real-time metrics, travel time estimations, and directions shown on GPS navigation apps.",
            "Distinct subgenres of heavy metal and loud guitar rock music.",
            "Clever prefix wordplay: inspect the opening 3 to 4 letters of each word to find baby animal names."
        ],
        "category_hints": {
            "yellow": "Synonyms for a microscopic speck, tiny crumb, or minute amount (e.g., 'not an ___ of truth', 'not a ___ of doubt').",
            "green": "Readouts and route information displayed on Google Maps, Waze, or Apple Maps during a trip.",
            "blue": "Heavy metal music classifications (think dark, slow, fast, or 90s-style fusion).",
            "purple": "Compound words and terms whose opening letters spell out baby animals (chick, cub, lamb, pup)."
        },
        "trap": {
            "title": "GREEK ALPHABET LETTERS",
            "body": "<strong>ETA, IOTA, LAMBDA, and NU</strong> appear to form a perfect set of four Greek alphabet letters! However, <strong>ETA</strong> belongs to Navigation App Info (Green), <strong>IOTA</strong> is a Tiny Amount (Yellow), <strong>NU</strong> belongs to Metal Subgenres (Blue / Nu-metal), and only <strong>LAMBDA</strong> belongs to Starting with Baby Animals (Purple / Lamb).",
            "bullets": [
                "<strong>IOTA, MODICUM, PARTICLE, SHRED</strong> belong to Yellow (Tiny Amount).",
                "<strong>DISTANCE, ETA, ROUTE, TRAFFIC</strong> belong to Green (Info on a Navigation App).",
                "<strong>BLACK, DOOM, NU, THRASH</strong> belong to Blue (Metal Subgenres).",
                "<strong>CHICKPEA, CUBISM, LAMBDA, PUPIL</strong> belong to Purple (Starting with Baby Animals)."
            ],
            "warning": "Do not burn a guess grouping Greek letters together!"
        }
    },
    "1376": {
        "difficulty": "3.7 / 5 (Clever Greek Letters Decoy & Baby Animals Prefix)",
        "dynamic": "Beware the enticing 4-word 'Greek Alphabet Letters' trap across ETA, IOTA, LAMBDA, and NU, which baits solvers away from all four true categories!",
        "nudges": [
            "Words describing a tiny, minute, or microscopic quantity or crumb.",
            "Real-time metrics, travel time estimations, and directions shown on GPS navigation apps.",
            "Distinct subgenres of heavy metal and loud guitar rock music.",
            "Clever prefix wordplay: inspect the opening 3 to 4 letters of each word to find baby animal names."
        ],
        "category_hints": {
            "yellow": "Synonyms for a microscopic speck, tiny crumb, or minute amount (e.g., 'not an ___ of truth', 'not a ___ of doubt').",
            "green": "Readouts and route information displayed on Google Maps, Waze, or Apple Maps during a trip.",
            "blue": "Heavy metal music classifications (think dark, slow, fast, or 90s-style fusion).",
            "purple": "Compound words and terms whose opening letters spell out baby animals (chick, cub, lamb, pup)."
        },
        "trap": {
            "title": "GREEK ALPHABET LETTERS",
            "body": "<strong>ETA, IOTA, LAMBDA, and NU</strong> appear to form a perfect set of four Greek alphabet letters! However, <strong>ETA</strong> belongs to Navigation App Info (Green), <strong>IOTA</strong> is a Tiny Amount (Yellow), <strong>NU</strong> belongs to Metal Subgenres (Blue / Nu-metal), and only <strong>LAMBDA</strong> belongs to Starting with Baby Animals (Purple / Lamb).",
            "bullets": [
                "<strong>IOTA, MODICUM, PARTICLE, SHRED</strong> belong to Yellow (Tiny Amount).",
                "<strong>DISTANCE, ETA, ROUTE, TRAFFIC</strong> belong to Green (Info on a Navigation App).",
                "<strong>BLACK, DOOM, NU, THRASH</strong> belong to Blue (Metal Subgenres).",
                "<strong>CHICKPEA, CUBISM, LAMBDA, PUPIL</strong> belong to Purple (Starting with Baby Animals)."
            ],
            "warning": "Do not burn a guess grouping Greek letters together!"
        }
    },
    "2026-11-23": {
        "difficulty": "3.7 / 5 (Clever Greek Letters Decoy & Baby Animals Prefix)",
        "dynamic": "Beware the enticing 4-word 'Greek Alphabet Letters' trap across ETA, IOTA, LAMBDA, and NU, which baits solvers away from all four true categories!",
        "nudges": [
            "Words describing a tiny, minute, or microscopic quantity or crumb.",
            "Real-time metrics, travel time estimations, and directions shown on GPS navigation apps.",
            "Distinct subgenres of heavy metal and loud guitar rock music.",
            "Clever prefix wordplay: inspect the opening 3 to 4 letters of each word to find baby animal names."
        ],
        "category_hints": {
            "yellow": "Synonyms for a microscopic speck, tiny crumb, or minute amount (e.g., 'not an ___ of truth', 'not a ___ of doubt').",
            "green": "Readouts and route information displayed on Google Maps, Waze, or Apple Maps during a trip.",
            "blue": "Heavy metal music classifications (think dark, slow, fast, or 90s-style fusion).",
            "purple": "Compound words and terms whose opening letters spell out baby animals (chick, cub, lamb, pup)."
        },
        "trap": {
            "title": "GREEK ALPHABET LETTERS",
            "body": "<strong>ETA, IOTA, LAMBDA, and NU</strong> appear to form a perfect set of four Greek alphabet letters! However, <strong>ETA</strong> belongs to Navigation App Info (Green), <strong>IOTA</strong> is a Tiny Amount (Yellow), <strong>NU</strong> belongs to Metal Subgenres (Blue / Nu-metal), and only <strong>LAMBDA</strong> belongs to Starting with Baby Animals (Purple / Lamb).",
            "bullets": [
                "<strong>IOTA, MODICUM, PARTICLE, SHRED</strong> belong to Yellow (Tiny Amount).",
                "<strong>DISTANCE, ETA, ROUTE, TRAFFIC</strong> belong to Green (Info on a Navigation App).",
                "<strong>BLACK, DOOM, NU, THRASH</strong> belong to Blue (Metal Subgenres).",
                "<strong>CHICKPEA, CUBISM, LAMBDA, PUPIL</strong> belong to Purple (Starting with Baby Animals)."
            ],
            "warning": "Do not burn a guess grouping Greek letters together!"
        }
    },
    "1260": {
        "difficulty": "3.8 / 5 (Tricky Wordplay & Decoy Trap)",
        "dynamic": "Watch out for the massive 6-word 'Alphabet Letter Homophones' trap across EYE, WHY, TEA, GEE, SEA, and EWE, plus liquid overlaps with SEA, BATH, TEA, and WELL.",
        "nudges": [
            "Words, nouns, and expressions describing a vast crowd, great amount, or countless multitude of elements.",
            "Conversational exclamations and introductory filler words spoken right before delivering a reaction or thought.",
            "Everyday compound phrases that all follow a light, sudsy, chewy, or popping spherical descriptor.",
            "Words that sound phonetically identical out loud to common English grammatical personal pronouns."
        ],
        "category_hints": {
            "yellow": "Nouns expressing a large number, aggregate multitude, or vast crowd (e.g., a sea of people, a host of problems).",
            "green": "Informal exclamations spoken at the beginning of a sentence before reacting (e.g., 'Gee!', 'Well!', 'Why!').",
            "blue": "Phrases completing 'BUBBLE ___' (think soothing bath time, chewy sweets, Taiwanese tea, and packaging protection).",
            "purple": "Pronoun homophones: words pronounced exactly like 'You', 'I', 'He', and 'We'."
        },
        "trap": {
            "title": "ALPHABET LETTER HOMOPHONES",
            "body": "<strong>EYE, WHY, TEA, GEE, SEA, and EWE</strong> tempt solvers into grouping words that sound like letters of the alphabet (I, Y, T, G, C, U)! However, TEA belongs to Bubble ___ (Blue), SEA is a Multitude (Yellow), GEE and WHY are Interjections (Green), and only EYE and EWE belong to Pronoun Homophones (Purple).",
            "bullets": [
                "<strong>HOST, MASS, SEA, SLEW</strong> belong to Yellow (Multitude).",
                "<strong>GEE, SAY, WELL, WHY</strong> belong to Green (Interjections Before a Reaction).",
                "<strong>BATH, GUM, TEA, WRAP</strong> belong to Blue (Bubble ___).",
                "<strong>EWE, EYE, HEE, WEE</strong> belong to Purple (Homophones of Pronouns)."
            ],
            "warning": "Do not waste a guess locking letter homophones together!"
        }
    },
    "1370": {
        "difficulty": "3.8 / 5 (Tricky Wordplay & Decoy Trap)",
        "dynamic": "Watch out for the massive 6-word 'Alphabet Letter Homophones' trap across EYE, WHY, TEA, GEE, SEA, and EWE, plus liquid overlaps with SEA, BATH, TEA, and WELL.",
        "nudges": [
            "Words, nouns, and expressions describing a vast crowd, great amount, or countless multitude of elements.",
            "Conversational exclamations and introductory filler words spoken right before delivering a reaction or thought.",
            "Everyday compound phrases that all follow a light, sudsy, chewy, or popping spherical descriptor.",
            "Words that sound phonetically identical out loud to common English grammatical personal pronouns."
        ],
        "category_hints": {
            "yellow": "Nouns expressing a large number, aggregate multitude, or vast crowd (e.g., a sea of people, a host of problems).",
            "green": "Informal exclamations spoken at the beginning of a sentence before reacting (e.g., 'Gee!', 'Well!', 'Why!').",
            "blue": "Phrases completing 'BUBBLE ___' (think soothing bath time, chewy sweets, Taiwanese tea, and packaging protection).",
            "purple": "Pronoun homophones: words pronounced exactly like 'You', 'I', 'He', and 'We'."
        },
        "trap": {
            "title": "ALPHABET LETTER HOMOPHONES",
            "body": "<strong>EYE, WHY, TEA, GEE, SEA, and EWE</strong> tempt solvers into grouping words that sound like letters of the alphabet (I, Y, T, G, C, U)! However, TEA belongs to Bubble ___ (Blue), SEA is a Multitude (Yellow), GEE and WHY are Interjections (Green), and only EYE and EWE belong to Pronoun Homophones (Purple).",
            "bullets": [
                "<strong>HOST, MASS, SEA, SLEW</strong> belong to Yellow (Multitude).",
                "<strong>GEE, SAY, WELL, WHY</strong> belong to Green (Interjections Before a Reaction).",
                "<strong>BATH, GUM, TEA, WRAP</strong> belong to Blue (Bubble ___).",
                "<strong>EWE, EYE, HEE, WEE</strong> belong to Purple (Homophones of Pronouns)."
            ],
            "warning": "Do not waste a guess locking letter homophones together!"
        }
    },
    "2026-11-22": {
        "difficulty": "3.8 / 5 (Tricky Wordplay & Decoy Trap)",
        "dynamic": "Watch out for the massive 6-word 'Alphabet Letter Homophones' trap across EYE, WHY, TEA, GEE, SEA, and EWE, plus liquid overlaps with SEA, BATH, TEA, and WELL.",
        "nudges": [
            "Words, nouns, and expressions describing a vast crowd, great amount, or countless multitude of elements.",
            "Conversational exclamations and introductory filler words spoken right before delivering a reaction or thought.",
            "Everyday compound phrases that all follow a light, sudsy, chewy, or popping spherical descriptor.",
            "Words that sound phonetically identical out loud to common English grammatical personal pronouns."
        ],
        "category_hints": {
            "yellow": "Nouns expressing a large number, aggregate multitude, or vast crowd (e.g., a sea of people, a host of problems).",
            "green": "Informal exclamations spoken at the beginning of a sentence before reacting (e.g., 'Gee!', 'Well!', 'Why!').",
            "blue": "Phrases completing 'BUBBLE ___' (think soothing bath time, chewy sweets, Taiwanese tea, and packaging protection).",
            "purple": "Pronoun homophones: words pronounced exactly like 'You', 'I', 'He', and 'We'."
        },
        "trap": {
            "title": "ALPHABET LETTER HOMOPHONES",
            "body": "<strong>EYE, WHY, TEA, GEE, SEA, and EWE</strong> tempt solvers into grouping words that sound like letters of the alphabet (I, Y, T, G, C, U)! However, TEA belongs to Bubble ___ (Blue), SEA is a Multitude (Yellow), GEE and WHY are Interjections (Green), and only EYE and EWE belong to Pronoun Homophones (Purple).",
            "bullets": [
                "<strong>HOST, MASS, SEA, SLEW</strong> belong to Yellow (Multitude).",
                "<strong>GEE, SAY, WELL, WHY</strong> belong to Green (Interjections Before a Reaction).",
                "<strong>BATH, GUM, TEA, WRAP</strong> belong to Blue (Bubble ___).",
                "<strong>EWE, EYE, HEE, WEE</strong> belong to Purple (Homophones of Pronouns)."
            ],
            "warning": "Do not waste a guess locking letter homophones together!"
        }
    },
    "1259": {
        "difficulty": "3.5 / 5 (Moderate-to-Tricky)",
        "dynamic": "Watch out for the tempting 'Scout Law & Virtues' trap across GIRL SCOUT, COURTESY, and HELPFULNESS, plus dessert ingredient overlaps with BUTTER, SUGAR, and FOOL.",
        "nudges": [
            "Four sweet baked confections, pantry staples, and beloved cookies often paired with milk or tea.",
            "Metrics, interpersonal qualities, and service dimensions evaluated on customer feedback surveys.",
            "Mystical archetypes and symbolic cards drawn from the Major Arcana of a divination tarot deck.",
            "Words that each naturally follow the phrase 'HOLD YOUR ___' in well-known expressions of restraint."
        ],
        "category_hints": {
            "yellow": "Sweet, crunchy or soft baked treats frequently found in bakeries and cookie boxes.",
            "green": "Service dimensions evaluated by businesses to measure customer happiness and support quality.",
            "blue": "Mystical Major Arcana cards traditionally preceded by 'THE' in fortune-telling tarot decks.",
            "purple": "Common idioms and sayings starting with 'HOLD YOUR' (e.g. your breath, your horses, your tongue)."
        },
        "trap": {
            "title": "SCOUT LAW & CIVIC VIRTUES",
            "body": "<strong>GIRL SCOUT, COURTESY, and HELPFULNESS</strong> tempt solvers into grouping Scout Law / civic virtues together! However, GIRL SCOUT belongs to Kinds of Cookies (Yellow), while COURTESY and HELPFULNESS are Things Rated in a Customer Survey (Green).",
            "bullets": [
                "<strong>BLACK AND WHITE, BUTTER, GIRL SCOUT, SUGAR</strong> belong to Yellow (Kinds of Cookies).",
                "<strong>COURTESY, HELPFULNESS, SATISFACTION, WAIT TIME</strong> belong to Green (Things Rated in a Customer Survey).",
                "<strong>Also beware:</strong> false dessert and baking ingredient overlaps with BUTTER, SUGAR, and FOOL!"
            ],
            "warning": "Do not waste a guess submitting Scout virtues together!"
        }
    },
    "1371": {
        "difficulty": "3.5 / 5 (Moderate-to-Tricky)",
        "dynamic": "Watch out for the tempting 'Scout Law & Virtues' trap across GIRL SCOUT, COURTESY, and HELPFULNESS, plus dessert ingredient overlaps with BUTTER, SUGAR, and FOOL.",
        "nudges": [
            "Four sweet baked confections, pantry staples, and beloved cookies often paired with milk or tea.",
            "Metrics, interpersonal qualities, and service dimensions evaluated on customer feedback surveys.",
            "Mystical archetypes and symbolic cards drawn from the Major Arcana of a divination tarot deck.",
            "Words that each naturally follow the phrase 'HOLD YOUR ___' in well-known expressions of restraint."
        ],
        "category_hints": {
            "yellow": "Sweet, crunchy or soft baked treats frequently found in bakeries and cookie boxes.",
            "green": "Service dimensions evaluated by businesses to measure customer happiness and support quality.",
            "blue": "Mystical Major Arcana cards traditionally preceded by 'THE' in fortune-telling tarot decks.",
            "purple": "Common idioms and sayings starting with 'HOLD YOUR' (e.g. your breath, your horses, your tongue)."
        },
        "trap": {
            "title": "SCOUT LAW & CIVIC VIRTUES",
            "body": "<strong>GIRL SCOUT, COURTESY, and HELPFULNESS</strong> tempt solvers into grouping Scout Law / civic virtues together! However, GIRL SCOUT belongs to Kinds of Cookies (Yellow), while COURTESY and HELPFULNESS are Things Rated in a Customer Survey (Green).",
            "bullets": [
                "<strong>BLACK AND WHITE, BUTTER, GIRL SCOUT, SUGAR</strong> belong to Yellow (Kinds of Cookies).",
                "<strong>COURTESY, HELPFULNESS, SATISFACTION, WAIT TIME</strong> belong to Green (Things Rated in a Customer Survey).",
                "<strong>Also beware:</strong> false dessert and baking ingredient overlaps with BUTTER, SUGAR, and FOOL!"
            ],
            "warning": "Do not waste a guess submitting Scout virtues together!"
        }
    },
    "2026-11-21": {
        "difficulty": "3.5 / 5 (Moderate-to-Tricky)",
        "dynamic": "Watch out for the tempting 'Scout Law & Virtues' trap across GIRL SCOUT, COURTESY, and HELPFULNESS, plus dessert ingredient overlaps with BUTTER, SUGAR, and FOOL.",
        "nudges": [
            "Four sweet baked confections, pantry staples, and beloved cookies often paired with milk or tea.",
            "Metrics, interpersonal qualities, and service dimensions evaluated on customer feedback surveys.",
            "Mystical archetypes and symbolic cards drawn from the Major Arcana of a divination tarot deck.",
            "Words that each naturally follow the phrase 'HOLD YOUR ___' in well-known expressions of restraint."
        ],
        "category_hints": {
            "yellow": "Sweet, crunchy or soft baked treats frequently found in bakeries and cookie boxes.",
            "green": "Service dimensions evaluated by businesses to measure customer happiness and support quality.",
            "blue": "Mystical Major Arcana cards traditionally preceded by 'THE' in fortune-telling tarot decks.",
            "purple": "Common idioms and sayings starting with 'HOLD YOUR' (e.g. your breath, your horses, your tongue)."
        },
        "trap": {
            "title": "SCOUT LAW & CIVIC VIRTUES",
            "body": "<strong>GIRL SCOUT, COURTESY, and HELPFULNESS</strong> tempt solvers into grouping Scout Law / civic virtues together! However, GIRL SCOUT belongs to Kinds of Cookies (Yellow), while COURTESY and HELPFULNESS are Things Rated in a Customer Survey (Green).",
            "bullets": [
                "<strong>BLACK AND WHITE, BUTTER, GIRL SCOUT, SUGAR</strong> belong to Yellow (Kinds of Cookies).",
                "<strong>COURTESY, HELPFULNESS, SATISFACTION, WAIT TIME</strong> belong to Green (Things Rated in a Customer Survey).",
                "<strong>Also beware:</strong> false dessert and baking ingredient overlaps with BUTTER, SUGAR, and FOOL!"
            ],
            "warning": "Do not waste a guess submitting Scout virtues together!"
        }
    },
    "1258": {
        "difficulty": "3.5 / 5 (Moderate-to-Tricky)",
        "dynamic": "Watch out for the 4-tier 'Beauty and the Beast' rainbow decoy across BEAST, CANDELABRA, CLOCK, and TEACUP, plus miniature dog and animal leads.",
        "nudges": [
            "Slang terms and informal descriptors for a person who possesses extraordinary skill or dominance at something.",
            "Active verbs meaning to observe, perceive, or detect something with your senses.",
            "Diminutive adjectives used to describe exceptionally small animal breeds or miniature varieties.",
            "Compound words and items whose final syllables spell out types of intimate women's underwear (Lingerie)."
        ],
        "category_hints": {
            "yellow": "Terms of high praise for someone who performs at an exceptional, unstoppable level.",
            "green": "Everyday verbs that describe catching sight of, observing, or registering something.",
            "blue": "Descriptive labels applied to miniature pets, teacup animals, and toy-sized companions.",
            "purple": "Hidden wordplay: words that conclude with intimate garments (BRA, SLIP, THONG, etc.)."
        },
        "trap": {
            "title": "BEAUTY AND THE BEAST / FAIRY TALE",
            "body": "<strong>BEAST, CANDELABRA, CLOCK, and TEACUP</strong> immediately tempt a Disney fairy tale character grouping! However, each tile belongs to a completely different tier.",
            "bullets": [
                "<strong>BEAST</strong> is Person Who Excels at Something (Yellow).",
                "<strong>CLOCK</strong> is Notice (Green).",
                "<strong>TEACUP</strong> is Descriptors for Small Animals (Blue).",
                "<strong>CANDELABRA</strong> ends in Lingerie / BRA (Purple)."
            ],
            "warning": "Do not burn a guess grouping fairy tale household characters together!"
        }
    },
    "1257": {
        "difficulty": "3.5 / 5 (Moderate-to-Tricky)",
        "dynamic": "Watch out for subterranean passage overlaps and false drink-suffix leads. Notice words with double meanings acting as both action verbs and nouns.",
        "nudges": [
            "Look for four action verbs that describe excavating or creating a hollow passage into the earth.",
            "Think about biological substances, fluids, or protective tissues derived directly from living trees.",
            "Identify four physical hardware parts, connectors, or controls found on everyday electrical household appliances.",
            "Examine the spelling of each word carefully; each one starts and ends with the exact same three letters."
        ],
        "category_hints": {
            "yellow": "Actions used when digging, boring shafts, or making hollow underground cavities.",
            "green": "Natural organic materials and fluids harvested directly from tree bark, trunks, or vascular systems.",
            "blue": "Physical external components, casings, and electrical connectors on powered appliances.",
            "purple": "Linguistic mirror symmetry: the first three letters are identical to the last three letters!"
        },
        "trap": {
            "title": "UNDERGROUND HOLES & PASSAGES",
            "body": "<strong>UNDERGROUND, TUNNEL, BURROW, BORE, and DIG</strong> tempt solvers into grouping 5 words related to subterranean passages! However, only four are verbs meaning to make a hole in the ground (Yellow tier).",
            "bullets": [
                "<strong>BORE, BURROW, DIG, TUNNEL</strong> belong to Yellow (Make a hole in the ground).",
                "<strong>UNDERGROUND</strong> actually belongs to Purple because it starts and ends with 'UND'!",
                "<strong>Also beware:</strong> false drink suffixes like EINSTEIN (stein), HOTSHOT (shot), and UNDERGROUND (round)."
            ],
            "warning": "Do not waste a guess submitting all five underground words!"
        }
    }
}


def _merge_auto_staged_index_hints() -> None:
    meta_file = Path(__file__).resolve().parent / "curated_daily_metadata.json"
    if not meta_file.exists():
        return
    try:
        store = json.loads(meta_file.read_text(encoding="utf-8").lstrip("\ufeff"))
        for dt_key, rec in store.get("puzzles", {}).items():
            ih = rec.get("index_hints")
            if isinstance(ih, dict):
                INDEX_HINTS.setdefault(dt_key, ih)
                if rec.get("puzzle_number") is not None:
                    INDEX_HINTS.setdefault(str(rec["puzzle_number"]), ih)
                if rec.get("api_id") is not None:
                    INDEX_HINTS.setdefault(str(rec["api_id"]), ih)
    except Exception:
        pass


_merge_auto_staged_index_hints()


def generate_index_html(puzzle_file="daily_puzzle.json", output_file="public/index.html"):
    p_path = Path(puzzle_file)
    if not p_path.exists():
        p_path = Path("public/daily_puzzle.json")
    puzzle = json.loads(p_path.read_text(encoding="utf-8"))
    
    words = puzzle.get("starting_board", [])
    categories = puzzle.get("categories", [])
    pid = puzzle.get("id", puzzle.get("puzzle_number", "1257"))
    pdate = puzzle.get("date", "2026-11-19")

    try:
        dt = datetime.strptime(pdate, "%Y-%m-%d")
        day_name = dt.strftime("%A")
        formatted_date = dt.strftime("%B %d, %Y")
        meta_date = dt.strftime("%a, %b %d, %Y")
    except Exception:
        day_name = "Thursday"
        formatted_date = pdate
        meta_date = pdate

    cat_by_tier = {c["tier"].lower(): c for c in categories}
    y_cat = cat_by_tier.get("yellow", {})
    g_cat = cat_by_tier.get("green", {})
    b_cat = cat_by_tier.get("blue", {})
    p_cat = cat_by_tier.get("purple", {})

    y_title = y_cat.get("title", "TIER 1")
    g_title = g_cat.get("title", "TIER 2")
    b_title = b_cat.get("title", "TIER 3")
    p_title = p_cat.get("title", "TIER 4")

    y_words_str = " &bull; ".join(y_cat.get("words", []))
    g_words_str = " &bull; ".join(g_cat.get("words", []))
    b_words_str = " &bull; ".join(b_cat.get("words", []))
    p_words_str = " &bull; ".join(p_cat.get("words", []))

    curated = INDEX_HINTS.get(str(pid)) or INDEX_HINTS.get(pdate)
    if not curated:
        curated = {
            "difficulty": "3.0 / 5 (Standard)",
            "dynamic": "Analyze polysemic words and multiple category candidates before committing your first guess.",
            "nudges": [
                f"Concepts related to {y_title.lower()}.",
                f"Characteristics tied to {g_title.lower()}.",
                f"Shared context or theme connecting {b_title.lower()}.",
                f"Wordplay, phrase completions, or patterns relating to {p_title.lower()}."
            ],
            "category_hints": {
                "yellow": f"Ideas, items, or actions associated with {y_title.lower()}.",
                "green": f"Terms representing {g_title.lower()}.",
                "blue": f"Items or expressions fitting {b_title.lower()}.",
                "purple": f"Linguistic trick, fill-in-the-blank, or wordplay around {p_title.lower()}."
            },
            "trap": {
                "title": "CROSS-CATEGORY OVERLAPS",
                "body": "Several words on today's board can fit into multiple candidate themes. Isolate the most constrained quartet first.",
                "bullets": [
                    f"Check {y_title} words carefully against other themes.",
                    f"Verify {g_title} and {b_title} boundaries.",
                    f"Keep an eye out for lateral wordplay in {p_title}."
                ],
                "warning": "Avoid guessing until candidate sets are separated!"
            }
        }

    trap_bullets_html = "\n".join(f'                        <li>{b}</li>' for b in curated["trap"]["bullets"])

    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-9227690723872378" crossorigin="anonymous"></script>
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-ERDGNDJ01Q"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){{dataLayer.push(arguments);}}
        gtag('js', new Date());
        gtag('config', 'G-ERDGNDJ01Q');
    </script>
    
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta name="description" content="Daily NYT Connections hints, clues, and spoiler-free category breakdowns for {day_name}, {meta_date} (Puzzle #{pid}). Avoid decoy traps with expert strategy.">
    <link rel="canonical" href="https://connectionsassistant.com/">
    
    <meta property="og:title" content="Today's NYT Connections Hints, Clues & Breakdown | Connections Grouping Assistant">
    <meta property="og:description" content="Zero-spoiler hints, trap alerts, and daily board analysis for NYT Connections Puzzle #{pid} ({formatted_date}).">
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://connectionsassistant.com/">
    <meta property="og:image" content="https://connectionsassistant.com/og-image.png">
    
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="Today's NYT Connections Hints, Clues & Breakdown | Connections Grouping Assistant">
    <meta name="twitter:description" content="Zero-spoiler hints, trap alerts, and daily board analysis for NYT Connections Puzzle #{pid} ({formatted_date}).">
    
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%232d3436'/%3E%3Crect x='4' y='4' width='10' height='10' rx='2.5' fill='%23f9ca24'/%3E%3Crect x='18' y='4' width='10' height='10' rx='2.5' fill='%236ab04c'/%3E%3Crect x='4' y='18' width='10' height='10' rx='2.5' fill='%234834d4'/%3E%3Crect x='18' y='18' width='10' height='10' rx='2.5' fill='%23be2edd'/%3E%3C/svg%3E">
    <title>Today's NYT Connections Hints, Clues & Breakdown | Connections Grouping Assistant</title>
    
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;0,9..144,700;1,9..144,600&family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="style.css?v=20261121c">

    <style>
        :root {{
            --canvas: #FAF8F5;
            --surface: #FFFFFF;
            --stone: #EFECE6;
            --stone-border: #D8D3C8;
            --ink: #141413;
            --ink-muted: #5C5A55;
            --accent: #E05A47;
            --accent-soft: #FDF0ED;
            --tier-yellow: #F9E076;
            --tier-green: #A0C35A;
            --tier-blue: #B0C4DE;
            --tier-purple: #DDA0DD;
            --border-lip: #141413;
            --radius-card: 16px;
        }}

        body {{
            background-color: var(--canvas);
            color: var(--ink);
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
            margin: 0;
            padding: 0;
            line-height: 1.6;
        }}

        .main-container {{
            max-width: 880px;
            margin: 0 auto;
            padding: 24px 16px 64px 16px;
            box-sizing: border-box;
        }}

        /* Hero CTA Card for Scratchboard */
        .scratchboard-hero-card {{
            background: linear-gradient(135deg, #2d3436 0%, #1e272e 100%);
            color: #ffffff;
            border: 2px solid var(--border-lip);
            border-radius: var(--radius-card);
            box-shadow: 4px 4px 0px var(--border-lip);
            padding: 24px;
            margin: 20px 0 28px 0;
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-sizing: border-box;
        }}
        @media (min-width: 640px) {{
            .scratchboard-hero-card {{
                flex-direction: row;
                align-items: center;
                justify-content: space-between;
                padding: 28px;
            }}
        }}

        .cta-content {{
            flex: 1;
        }}

        .cta-badge {{
            display: inline-block;
            background: #f9ca24;
            color: #2d3436;
            font-size: 11px;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 4px 10px;
            border-radius: 20px;
            margin-bottom: 8px;
        }}

        .scratchboard-hero-card h3 {{
            margin: 0 0 6px 0;
            font-family: 'Fraunces', serif;
            font-size: 22px;
            color: #ffffff;
            letter-spacing: -0.01em;
        }}

        .scratchboard-hero-card p {{
            margin: 0;
            font-size: 14px;
            color: #dfe6e9;
            line-height: 1.5;
        }}

        .btn-launch-scratchboard {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            background: #f9ca24;
            color: #141413;
            font-size: 15px;
            font-weight: 800;
            padding: 14px 22px;
            border-radius: 12px;
            text-decoration: none;
            border: 2px solid var(--border-lip);
            box-shadow: 3px 3px 0px #000;
            white-space: nowrap;
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }}
        .btn-launch-scratchboard:hover {{
            transform: translate(-1px, -1px);
            box-shadow: 4px 4px 0px #000;
        }}

        /* Content Card Component */
        .content-card {{
            background: var(--surface);
            border: 2px solid var(--border-lip);
            border-radius: var(--radius-card);
            box-shadow: 4px 4px 0px var(--border-lip);
            padding: 24px;
            margin-bottom: 24px;
            box-sizing: border-box;
        }}

        .section-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 14px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--stone);
        }}

        .section-header h2 {{
            margin: 0;
            font-family: 'Fraunces', serif;
            font-size: 22px;
            color: var(--ink);
            letter-spacing: -0.01em;
        }}

        .badge-pill {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            padding: 4px 10px;
            border-radius: 20px;
            border: 1.5px solid var(--border-lip);
        }}
        .badge-zero-spoiler {{
            background: #e6f9ed;
            color: #1b663e;
        }}
        .badge-warning {{
            background: #fff3cd;
            color: #856404;
        }}
        .badge-danger {{
            background: #f8d7da;
            color: #721c24;
        }}

        /* Starting Board Grid */
        .starting-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 8px;
            margin: 16px 0;
            width: 100%;
            box-sizing: border-box;
        }}
        .board-tile {{
            background: var(--stone);
            border: 1.5px solid var(--border-lip);
            border-radius: 8px;
            padding: 10px 2px;
            text-align: center;
            font-size: clamp(10px, 2.7vw, 13px);
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: -0.02em;
            color: var(--ink);
            user-select: none;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 48px;
            min-width: 0;
            width: 100%;
            box-sizing: border-box;
            overflow-wrap: break-word;
            word-break: break-word;
            hyphens: auto;
            line-height: 1.15;
        }}

        /* Accordion / Spoiler Toggle */
        details.spoiler-toggle {{
            background: var(--canvas);
            border: 1.5px solid var(--border-lip);
            border-radius: 10px;
            margin-bottom: 12px;
            overflow: hidden;
            transition: background 0.2s ease;
        }}
        details.spoiler-toggle[open] {{
            background: #ffffff;
        }}
        details.spoiler-toggle summary {{
            padding: 14px 16px;
            font-weight: 700;
            font-size: 15px;
            cursor: pointer;
            user-select: none;
            display: flex;
            align-items: center;
            justify-content: space-between;
            outline: none;
        }}
        details.spoiler-toggle summary::-webkit-details-marker {{
            display: none;
        }}
        details.spoiler-toggle summary::after {{
            content: "Reveal ▾";
            font-size: 12px;
            font-weight: 800;
            color: var(--ink-muted);
            background: var(--stone);
            border: 1px solid var(--border-lip);
            border-radius: 4px;
            padding: 2px 6px;
        }}
        details.spoiler-toggle[open] summary::after {{
            content: "Hide ▴";
            background: #fee2e2;
            color: #991b1b;
        }}
        .spoiler-body {{
            padding: 16px;
            border-top: 1.5px solid var(--border-lip);
            font-size: 14.5px;
            line-height: 1.6;
        }}

        /* Clue Box Colors */
        .hint-box {{
            padding: 12px 14px;
            border-radius: 8px;
            border: 1.5px solid var(--border-lip);
            margin-top: 8px;
            font-weight: 600;
        }}
        .hint-yellow {{ background: #fffbeb; color: #92400e; }}
        .hint-green  {{ background: #f0fdf4; color: #166534; }}
        .hint-blue   {{ background: #eff6ff; color: #1e40af; }}
        .hint-purple {{ background: #faf5ff; color: #6b21a8; }}

        /* Solved Category Row */
        .solved-group {{
            border: 1.5px solid var(--border-lip);
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 10px;
        }}
        .solved-yellow {{ background: var(--tier-yellow); }}
        .solved-green  {{ background: var(--tier-green); }}
        .solved-blue   {{ background: var(--tier-blue); }}
        .solved-purple {{ background: var(--tier-purple); }}

        .solved-group h4 {{
            margin: 0 0 4px 0;
            font-size: 14.5px;
            font-weight: 800;
            text-transform: uppercase;
        }}
        .solved-words {{
            font-size: 13.5px;
            font-weight: 700;
            letter-spacing: 0.02em;
        }}

        .video-container {{
            position: relative;
            padding-bottom: 56.25%;
            height: 0;
            overflow: hidden;
            border: 2px solid var(--border-lip);
            border-radius: 12px;
            margin: 16px 0 8px 0;
            background: #000;
        }}
        .video-container iframe {{
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            border: 0;
        }}

        @media (max-width: 768px) {{
            .nav-container {{
                display: flex;
                flex-wrap: wrap;
                align-items: center;
                justify-content: space-between;
                padding: 10px 14px 8px 14px;
                gap: 8px 0;
            }}
            .brand-group {{
                order: 0;
                display: flex;
                align-items: center;
            }}
            .brand-title {{
                font-size: 18px;
                white-space: nowrap;
                letter-spacing: -0.01em;
            }}
            .nav-right {{
                display: contents;
            }}
            .streak-pill {{
                order: 1;
                font-size: 11.5px;
                padding: 4px 10px;
                margin-left: auto;
                flex-shrink: 0;
                white-space: nowrap;
            }}
            .nav-links {{
                order: 2;
                width: 100%;
                display: flex;
                align-items: center;
                gap: 6px;
                overflow-x: auto;
                white-space: nowrap;
                padding: 6px 0 2px 0;
                -webkit-overflow-scrolling: touch;
                scrollbar-width: none;
            }}
            .nav-links::-webkit-scrollbar {{
                display: none;
            }}
            .nav-links a {{
                margin: 0;
                font-size: 12px;
                font-weight: 700;
                padding: 5px 10px;
                border-radius: 8px;
                background: var(--stone);
                border: 1px solid var(--stone-border);
                color: var(--ink);
                text-decoration: none;
                flex-shrink: 0;
                transition: background 0.15s, color 0.15s;
            }}
            .nav-links a:hover,
            .nav-links a.active {{
                background: #141413;
                color: #ffffff !important;
                border-color: #141413;
            }}
        }}

        @media (max-width: 600px) {{
            html, body {{
                overflow-x: hidden;
            }}
            .main-container {{
                padding: 12px 10px 48px 10px;
                width: 100%;
                max-width: 100vw;
                box-sizing: border-box;
            }}
            .content-card {{
                padding: 14px 10px;
                margin-bottom: 16px;
                border-radius: 12px;
                box-shadow: 3px 3px 0px var(--border-lip);
            }}
            .section-header h2 {{
                font-size: 18px;
            }}
            .starting-grid {{
                gap: 5px;
                margin: 12px 0;
            }}
            .board-tile {{
                font-size: clamp(9px, 2.5vw, 11px);
                padding: 6px 1px;
                min-height: 44px;
                border-radius: 6px;
            }}
            .scratchboard-hero-card {{
                padding: 16px 14px;
                flex-direction: column;
                align-items: stretch;
                gap: 12px;
                margin: 14px 0 20px 0;
            }}
            .btn-launch-scratchboard {{
                width: 100%;
                text-align: center;
                padding: 12px 16px;
                font-size: 14px;
                box-sizing: border-box;
            }}
            .spoiler-body {{
                padding: 12px 10px;
            }}
            details.spoiler-toggle summary {{
                padding: 12px 10px;
                font-size: 13.5px;
            }}
        }}
    </style>
    
    <!-- JSON-LD Structured Data -->
    <script type="application/ld+json">
    {{
      "@context": "https://schema.org",
      "@type": "Article",
      "headline": "Today's NYT Connections Hints, Clues & Solved Answers for {day_name}, {meta_date}",
      "description": "Daily independent puzzle analysis, progressive hints, decoy trap alerts, and category breakdowns for NYT Connections #{pid}.",
      "datePublished": "{pdate}T00:00:00-05:00",
      "dateModified": "{pdate}T00:00:00-05:00",
      "author": {{
        "@type": "Person",
        "name": "Connections Assistant Coach"
      }},
      "publisher": {{
        "@type": "Organization",
        "name": "Connections Grouping Assistant",
        "url": "https://connectionsassistant.com/"
      }},
      "mainEntityOfPage": "https://connectionsassistant.com/"
    }}
    </script>
</head>
<body>
    <header>
        <div class="nav-container">
            <a href="index.html" class="brand-group">
                <span class="brand-title">Connections Assistant</span>
            </a>
            <div class="nav-right">
                <div class="streak-pill" id="streakPill" title="Daily Solver Streak">
                    🔥 <span id="streakCount">1</span> Day Streak
                </div>
                <div class="nav-links">
                    <a href="index.html" class="active" style="font-weight: 800; color: #2d3436;">Daily Hints</a>
                    <a href="scratchboard.html">Scratchboard</a>
                    <a href="breakdowns.html">Breakdowns</a>
                    <a href="guides.html">Articles</a>
                    <a href="nyt-connections-guide.html">Guide</a>
                    <a href="strategy.html">Strategy</a>
                    <a href="faq.html">FAQ</a>
                </div>
            </div>
        </div>
    </header>

    <div class="main-container">
        <!-- Top Announcement Bar -->
        <a href="scratchboard.html" class="announcement-banner" style="background: #fef3c7; color: #92400e; border-color: #fde68a; margin-bottom: 20px;">
            <span>⚡ Need to test candidate groups with zero spoilers? Try the <strong>Interactive Scratchboard</strong> &rarr;</span>
        </a>

        <!-- Hero Header -->
        <div style="margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                <span class="badge-pill badge-zero-spoiler">Zero-Spoiler Mode Available</span>
                <span style="font-size: 13px; color: var(--ink-muted); font-weight: 700;">Daily Companion</span>
            </div>
            <h1 style="font-family: 'Fraunces', serif; font-size: 32px; margin: 0 0 6px 0; line-height: 1.2; letter-spacing: -0.02em;">
                NYT Connections Hints, Clues &amp; Daily Breakdown
            </h1>
            <p style="font-size: 17px; font-weight: 700; color: #6c5ce7; margin: 0 0 10px 0;">
                {day_name}, {formatted_date} &bull; Puzzle #{pid}
            </p>
            <p style="font-size: 15px; color: var(--ink-muted); margin: 0; max-width: 720px;">
                Welcome to your friendly, zero-spoiler daily companion for the New York Times Connections word puzzle. Follow our gentle hint ladder at your own pace without accidental spoilers.
            </p>
        </div>

        <!-- Featured Scratchboard Hero Card -->
        <div class="scratchboard-hero-card">
            <div class="cta-content">
                <span class="cta-badge">Interactive Practice Grid</span>
                <h3>Test Word Groups Before Guessing on NYT</h3>
                <p>Not ready for clues yet? Shuffle today's 16 words, test candidate quartets, and use Quick Paste on our dedicated zero-spoiler scratchboard.</p>
            </div>
            <a href="scratchboard.html" class="btn-launch-scratchboard">⚡ Open Scratchboard &rarr;</a>
        </div>

        <!-- Level 1: Starting Board at a Glance (100% Zero Spoilers) -->
        <div class="content-card">
            <div class="section-header">
                <h2>1. Today's Starting Board</h2>
                <span class="badge-pill badge-zero-spoiler">Zero Spoilers</span>
            </div>
            <p style="font-size: 14px; color: var(--ink-muted); margin: 0 0 12px 0;">
                Here are the 16 words exactly as presented on the official board today. Look for subtle multiple meanings (polysemes) and shared grammatical roles before locking in any guesses:
            </p>
            
            <div class="starting-grid">
'''

    for w in words:
        html += f'                <div class="board-tile">{w}</div>\n'

    html += f'''            </div>

            <div style="background: var(--canvas); border: 1.5px solid var(--border-lip); border-radius: 8px; padding: 12px 14px; font-size: 13.5px; margin-top: 14px;">
                <strong>Board Difficulty Rating:</strong> {curated['difficulty']}.<br>
                <strong>Key Dynamic:</strong> {curated['dynamic']}
            </div>
        </div>

        <!-- Level 2: Thematic Nudges (Zero Spoilers) -->
        <div class="content-card">
            <div class="section-header">
                <h2>2. Thematic Nudges</h2>
                <span class="badge-pill badge-zero-spoiler">Zero Spoilers</span>
            </div>
            <p style="font-size: 14px; color: var(--ink-muted); margin: 0 0 14px 0;">
                These thinking prompts guide your lateral awareness without revealing any category titles or words:
            </p>

            <ul style="padding-left: 20px; margin: 0; font-size: 14.5px; line-height: 1.8;">
                <li><strong>Nudge 1 (Yellow Theme):</strong> {curated['nudges'][0]}</li>
                <li><strong>Nudge 2 (Green Theme):</strong> {curated['nudges'][1]}</li>
                <li><strong>Nudge 3 (Blue Theme):</strong> {curated['nudges'][2]}</li>
                <li><strong>Nudge 4 (Purple Theme):</strong> {curated['nudges'][3]}</li>
            </ul>
        </div>

        <!-- Level 3: Category Clues (Click to Reveal) -->
        <div class="content-card">
            <div class="section-header">
                <h2>3. Category Clues</h2>
                <span class="badge-pill badge-warning">Click to Reveal</span>
            </div>
            <p style="font-size: 14px; color: var(--ink-muted); margin: 0 0 14px 0;">
                Need a stronger clue? Expand each category tier below to see the theme definition without spoiling the exact word list:
            </p>

            <details class="spoiler-toggle">
                <summary>🟨 Yellow Category Theme Clue</summary>
                <div class="spoiler-body">
                    <p style="margin: 0 0 6px 0;"><strong>Theme Definition:</strong> {y_title}.</p>
                    <div class="hint-box hint-yellow">
                        {curated['category_hints']['yellow']}
                    </div>
                </div>
            </details>

            <details class="spoiler-toggle">
                <summary>🟩 Green Category Theme Clue</summary>
                <div class="spoiler-body">
                    <p style="margin: 0 0 6px 0;"><strong>Theme Definition:</strong> {g_title}.</p>
                    <div class="hint-box hint-green">
                        {curated['category_hints']['green']}
                    </div>
                </div>
            </details>

            <details class="spoiler-toggle">
                <summary>🟦 Blue Category Theme Clue</summary>
                <div class="spoiler-body">
                    <p style="margin: 0 0 6px 0;"><strong>Theme Definition:</strong> {b_title}.</p>
                    <div class="hint-box hint-blue">
                        {curated['category_hints']['blue']}
                    </div>
                </div>
            </details>

            <details class="spoiler-toggle">
                <summary>🟪 Purple Category Theme Clue</summary>
                <div class="spoiler-body">
                    <p style="margin: 0 0 6px 0;"><strong>Theme Definition:</strong> {p_title}.</p>
                    <div class="hint-box hint-purple">
                        {curated['category_hints']['purple']}
                    </div>
                </div>
            </details>
        </div>

        <!-- Level 4: Friendly Heads-Up: Red Herring Watch (Click to Reveal) -->
        <div class="content-card">
            <div class="section-header">
                <h2>4. Friendly Heads-Up: Today's Red Herring Watch</h2>
                <span class="badge-pill badge-warning">Decoy Watch</span>
            </div>
            <p style="font-size: 14px; color: var(--ink-muted); margin: 0 0 14px 0;">
                Today's board features a playful overlap designed to tug at your first glance:
            </p>

            <details class="spoiler-toggle">
                <summary>⚠️ Peek at Today's Primary Decoy Overlap ("{curated['trap']['title']}")</summary>
                <div class="spoiler-body">
                    <div style="background: #fef2f2; border: 1.5px solid #ef4444; border-radius: 8px; padding: 14px; margin-bottom: 12px; color: #991b1b;">
                        <h4 style="margin: 0 0 6px 0; font-size: 15px;">🕵️ Clever Decoy Overlap: "{curated['trap']['title']}"</h4>
                        <p style="margin: 0; font-size: 14px;">
                            {curated['trap']['body']}
                        </p>
                    </div>
                    <ul style="padding-left: 20px; font-size: 14px; line-height: 1.8; margin: 0;">
{trap_bullets_html}
                    </ul>
                    <p style="margin: 12px 0 0 0; font-size: 13.5px; font-weight: 700; color: #b91c1c;">
                        {curated['trap']['warning']}
                    </p>
                </div>
            </details>
        </div>

        <!-- Level 5: Full Solutions & Video Walkthrough (Gated by Double Warning) -->
        <div class="content-card">
            <div class="section-header">
                <h2>5. Complete Solved Answers &amp; Video Walkthrough</h2>
                <span class="badge-pill badge-danger">Full Spoilers</span>
            </div>
            <p style="font-size: 14px; color: var(--ink-muted); margin: 0 0 14px 0;">
                Ready to verify your answers or see the completed board? Expand below for the full solution:
            </p>

            <details class="spoiler-toggle">
                <summary>🚨 Reveal All 4 Solved Categories</summary>
                <div class="spoiler-body">
                    <div class="solved-group solved-yellow">
                        <h4>🟨 Yellow: {y_title}</h4>
                        <div class="solved-words">{y_words_str}</div>
                    </div>
                    <div class="solved-group solved-green">
                        <h4>🟩 Green: {g_title}</h4>
                        <div class="solved-words">{g_words_str}</div>
                    </div>
                    <div class="solved-group solved-blue">
                        <h4>🟦 Blue: {b_title}</h4>
                        <div class="solved-words">{b_words_str}</div>
                    </div>
                    <div class="solved-group solved-purple">
                        <h4>🟪 Purple: {p_title}</h4>
                        <div class="solved-words">{p_words_str}</div>
                    </div>

                    <p style="font-size: 13px; color: var(--ink-muted); margin: 12px 0 0 0;">
                        Looking for detailed word origins and full breakdowns? Explore our <a href="breakdowns.html">Daily Word Guide &amp; Masterclass Archive</a>.
                    </p>
                </div>
            </details>
        </div>

        <!-- Level 6: Strategic Companion & Solving Philosophy -->
        <div class="content-card">
            <div class="section-header">
                <h2>6. Master NYT Connections Strategy</h2>
                <span class="badge-pill badge-zero-spoiler">Educational</span>
            </div>
            <p style="font-size: 14.5px; line-height: 1.7; margin: 0 0 12px 0;">
                NYT Connections puzzles are constructed around linguistic overlaps and semantic decoys. To consistently preserve your streak:
            </p>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-top: 14px;">
                <div style="background: var(--canvas); border: 1.5px solid var(--border-lip); border-radius: 8px; padding: 14px;">
                    <h4 style="margin: 0 0 6px 0; font-size: 15px;">🛡️ Navigate 5-Word Overlaps Calmly</h4>
                    <p style="margin: 0; font-size: 13px; color: var(--ink-muted); line-height: 1.5;">
                        Whenever 5 words seem to fit one theme, pause before submitting and let the rest of the board point out the extra Bridge Tile.
                    </p>
                    <a href="guides/five-word-trap-elimination.html" style="display: inline-block; margin-top: 8px; font-size: 12.5px; font-weight: 700; color: #6c5ce7;">Read 5-Word Elimination Guide &rarr;</a>
                </div>
                <div style="background: var(--canvas); border: 1.5px solid var(--border-lip); border-radius: 8px; padding: 14px;">
                    <h4 style="margin: 0 0 6px 0; font-size: 15px;">⚡ Practice with the Scratchboard</h4>
                    <p style="margin: 0; font-size: 13px; color: var(--ink-muted); line-height: 1.5;">
                        Pre-solve all four quartets cleanly before clicking Submit. Experiment and shuffle candidate pairs risk-free.
                    </p>
                    <a href="scratchboard.html" style="display: inline-block; margin-top: 8px; font-size: 12.5px; font-weight: 700; color: #6c5ce7;">Launch Scratchboard &rarr;</a>
                </div>
                <div style="background: var(--canvas); border: 1.5px solid var(--border-lip); border-radius: 8px; padding: 14px;">
                    <h4 style="margin: 0 0 6px 0; font-size: 15px;">📖 Comprehensive Rules &amp; Tiers</h4>
                    <p style="margin: 0; font-size: 13px; color: var(--ink-muted); line-height: 1.5;">
                        Understand Yellow-through-Purple difficulty tiers, wordplay taxonomy, and empirical solver studies in our core guide.
                    </p>
                    <a href="nyt-connections-guide.html" style="display: inline-block; margin-top: 8px; font-size: 12.5px; font-weight: 700; color: #6c5ce7;">Read NYT Guide &rarr;</a>
                </div>
            </div>
            <div style="margin-top: 16px; padding-top: 14px; border-top: 1px solid var(--stone-border); display: flex; flex-wrap: wrap; gap: 10px; align-items: center; justify-content: space-between;">
                <div style="font-size: 13px; color: var(--ink-muted); line-height: 1.55;">
                    <strong>Featured Deep Dives:</strong>
                    <a href="guides/purple-category-wordplay-taxonomy.html" style="color: #6c5ce7; font-weight: 600; text-decoration: none;">Purple Wordplay Taxonomy</a> &bull;
                    <a href="guides/pre-solving-method-perfect-streaks.html" style="color: #6c5ce7; font-weight: 600; text-decoration: none;">Pre-Solving Method</a> &bull;
                    <a href="guides/parts-of-speech-pos-camouflage.html" style="color: #6c5ce7; font-weight: 600; text-decoration: none;">Noun-Verb Camouflage</a> &bull;
                    <a href="guides/compound-words-and-missing-link-phrases.html" style="color: #6c5ce7; font-weight: 600; text-decoration: none;">Compound Missing-Links</a> &bull;
                    <a href="strategy.html" style="color: #6c5ce7; font-weight: 600; text-decoration: none;">Cognitive Drills</a>
                </div>
                <a href="guides.html" style="font-size: 13px; font-weight: 700; color: #6c5ce7; text-decoration: none; white-space: nowrap;">Browse All 14 Field Guides &rarr;</a>
            </div>
        </div>
    </div>

    <footer>
        <p>&copy; 2026 Connections Grouping Assistant. Independent Puzzle Companion.</p>
        <p style="font-size: 11px; opacity: 0.8; margin: 4px auto 12px; max-width: 600px;">
            Connections Grouping Assistant is an independent educational companion and is not affiliated with, sponsored by, or endorsed by The New York Times Company.
        </p>
        <div class="footer-links">
            <a href="index.html">Daily Hints</a>
            <a href="guides.html">Articles</a>
            <a href="scratchboard.html">Scratchboard</a>
            <a href="breakdowns.html">Breakdowns</a>
            <a href="about.html">About</a>
            <a href="privacy.html">Privacy Policy</a>
            <a href="terms.html">Terms of Service</a>
            <a href="contact.html">Contact Us</a>
        </div>
    </footer>
</body>
</html>
'''
    Path(output_file).write_text(html, encoding="utf-8")
    print(f"Generated {output_file} successfully. Size: {len(html)} bytes.")

if __name__ == "__main__":
    generate_index_html()
