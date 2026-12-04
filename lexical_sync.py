import json
import re
import urllib.request
import urllib.error
from pathlib import Path
from typing import Dict, Any

# High-quality curated lexicon for today's & recent puzzles
BUILTIN_LEXICON: Dict[str, Dict[str, str]] = {
    # 2026-12-04 (Puzzle #1272)
    "FOUL": {
        "ipa": "faʊl",
        "pos": "adjective",
        "definition": "Having a sharply unpleasant, offensive, or fetid odor.",
        "etymology": "From Old English fūl ('rotten, unclean, offensive to the senses'), from Proto-Germanic *fūlaz.",
        "sentence": "Leaving wet gym gear zipped inside a duffel bag all weekend guarantees a foul odor by Monday morning."
    },
    "FUNKY": {
        "ipa": "ˈfʌŋ.ki",
        "pos": "adjective",
        "definition": "Having a strong, musty, earthy, or pungent smell, such as aged wash-rind cheese.",
        "etymology": "From 17th-century English funk ('strong smell or stale tobacco smoke'), likely from dialectal French funkier ('to blow smoke').",
        "sentence": "Aged French cheeses often greet the nose with a delightfully funky aroma before revealing a rich, nutty flavor."
    },
    "RANK": {
        "ipa": "ræŋk",
        "pos": "adjective",
        "definition": "Strong-smelling, rancid, or offensively pungent—unrelated to military or biological hierarchy.",
        "etymology": "From Old English ranc ('proud, strong, overripe, rancid'); sensory sense 'foul-smelling' dates to the 14th century.",
        "sentence": "Though rank sits right above order to tease a hierarchy link, here it describes the rank smell of stagnant pond water."
    },
    "RIPE": {
        "ipa": "raɪp",
        "pos": "adjective",
        "definition": "Colloquially pungent, gamy, or noticeably smelly from age or exertion.",
        "etymology": "From Old English rīpe ('ready for harvesting, mature'); humorous extended sense 'high-smelling' emerged in the 19th century.",
        "sentence": "After three days of summer campfire hiking without a shower, everyone's hiking socks were getting decidedly ripe."
    },
    "CAST": {
        "ipa": "kæst",
        "pos": "noun",
        "definition": "The ensemble of actors credited in a film, listed alongside showtimes and reviews.",
        "etymology": "From Old Norse kasta ('to throw'); theatrical sense ('assignment of actors to roles') dates to 1631.",
        "sentence": "Before picking Friday night's movie, she scanned the listing to see which favorite actors were in the cast."
    },
    "RATING": {
        "ipa": "ˈreɪ.tɪŋ",
        "pos": "noun",
        "definition": "The audience-suitability classification (such as PG, PG-13, or R) or critical score displayed on a movie listing.",
        "etymology": "Verbal noun from rate (from Old French rate, from Latin rata pars 'reckoned share'); MPA film ratings debuted in 1968.",
        "sentence": "Parents checked the theater listing's PG rating before buying matinee tickets for the whole family."
    },
    "RUNTIME": {
        "ipa": "ˈrʌn.taɪm",
        "pos": "noun",
        "definition": "The total duration of a motion picture from opening credits to closing roll, typically listed in hours and minutes.",
        "etymology": "20th-century compound of run + time denoting exhibition length in cinema schedules and streaming menus.",
        "sentence": "With a brisk ninety-four-minute runtime, the indie comedy makes an easy, enjoyable weeknight watch."
    },
    "SYNOPSIS": {
        "ipa": "sɪˈnɑːp.sɪs",
        "pos": "noun",
        "definition": "A brief spoiler-free plot summary printed on a movie listing or streaming card.",
        "etymology": "Late Latin synopsis, from Greek synopsis ('a general view at a glance'), from syn- ('together') + opsis ('sight').",
        "sentence": "Reading the two-sentence synopsis on the theater guide sold us immediately on the mystery thriller."
    },
    "CLASS": {
        "ipa": "klæs",
        "pos": "noun",
        "definition": "A major biological taxonomic rank sitting below phylum and above order (such as Mammalia or Aves).",
        "etymology": "From French classe, from Latin classis ('division, group'); formalized in biological taxonomy by Carl Linnaeus in 1735.",
        "sentence": "Whales, bats, and humans all belong to the biological class Mammalia."
    },
    "FAMILY": {
        "ipa": "ˈfæm.ə.li",
        "pos": "noun",
        "definition": "A biological taxonomic rank sitting below order and above genus (such as Felidae for cats or Rosaceae for roses).",
        "etymology": "From Latin familia ('household'); introduced into botanical taxonomy by French botanist Pierre Magnol in 1689.",
        "sentence": "Apples, pears, peaches, and garden roses are all cousins inside the botanical family Rosaceae."
    },
    "KINGDOM": {
        "ipa": "ˈkɪŋ.dəm",
        "pos": "noun",
        "definition": "One of the highest broad tiers of biological classification, such as Animalia, Plantae, or Fungi.",
        "etymology": "From Old English cyningdōm; Linnaeus divided the natural world into kingdoms in his 1735 Systema Naturae.",
        "sentence": "Mushrooms and yeasts occupy their own distinct biological kingdom, separate from plants and animals."
    },
    "ORDER": {
        "ipa": "ˈɔːr.dɚ",
        "pos": "noun",
        "definition": "A biological taxonomic rank sitting below class and above family (such as Carnivora or Primates).",
        "etymology": "From Old French ordre, from Latin ōrdō ('row, rank, series'); adopted as a formal taxonomic tier by Linnaeus.",
        "sentence": "Butterflies and moths share the scientific order Lepidoptera, named for their tiny wing scales."
    },
    "CANNES": {
        "ipa": "kæn",
        "pos": "proper noun (homophone)",
        "definition": "French Riviera film-festival city whose common American English pronunciation (/kæn/) sounds identical to 'can' (slang for toilet).",
        "etymology": "From Occitan Canas ('reeds'); placed beside SYNOPSIS as a cinema decoy while homophonically matching 'the can'.",
        "sentence": "Though Cannes tempts film buffs toward the movie listing group, its spoken American pronunciation sounds just like 'can'."
    },
    "JAWN": {
        "ipa": "dʒɔːn",
        "pos": "noun (homophone)",
        "definition": "Versatile Philadelphia regional slang noun referring to any person, place, or thing; sounds identical to 'john' (slang for toilet).",
        "etymology": "Late-20th-century Philadelphia English evolution of New York City 'joint'; homophone of 'john' (from 17th-century 'Cousin John').",
        "sentence": "In Philadelphia, 'jawn' can stand in for almost any noun—and spoken aloud, it sounds identical to 'john'."
    },
    "LIEU": {
        "ipa": "luː",
        "pos": "noun (homophone)",
        "definition": "Stead or place (used in the phrase 'in lieu of'); pronounced /luː/, identical to British-derived slang 'loo' (toilet).",
        "etymology": "From Old French lieu ('place'), from Latin locus; exact phonetic twin of 'loo'.",
        "sentence": "Used in phrases like 'in lieu of flowers,' the word lieu sounds identical out loud to 'loo'."
    },
    "THROWN": {
        "ipa": "θroʊn",
        "pos": "past participle (homophone)",
        "definition": "Past participle of throw ('tossed through the air'); exact homophone of 'throne' (humorous slang for a toilet).",
        "etymology": "From Old English thrāwan ('to twist, hurl'); phonetically identical to royal 'throne' ('the porcelain throne').",
        "sentence": "Sitting on Row 1 near cast, thrown disguises itself as a tossing verb while sounding identical to 'throne'."
    },
    # 2026-12-03 (Puzzle #1271)
    "BOIL": {
        "ipa": "bɔɪl",
        "pos": "verb",
        "definition": "To cook an egg in its shell by submerging it in bubbling hot water until soft- or hard-set.",
        "etymology": "From Old French boillir, from Latin bullīre ('to bubble, seethe'), from bulla ('bubble').",
        "sentence": "For a quick weekday breakfast, bring a small pot of water to a gentle simmer and boil two eggs for seven minutes."
    },
    "DEVIL": {
        "ipa": "ˈdɛv.əl",
        "pos": "verb",
        "definition": "To prepare halved hard-boiled eggs by mashing the yolks with mustard, mayonnaise, and paprika.",
        "etymology": "18th-century British culinary verb derived from noun devil, originally describing dishes seasoned lively with mustard, cayenne, or pepper.",
        "sentence": "Every summer picnic, our neighbors devil a dozen eggs with Dijon mustard and smoked paprika."
    },
    "FRY": {
        "ipa": "fraɪ",
        "pos": "verb",
        "definition": "To cook a cracked egg in butter or oil in a hot skillet—sunny-side up or over easy.",
        "etymology": "From Old French frire, from Latin frīgere ('to roast or cook in fat').",
        "sentence": "Melt a pat of butter in the cast-iron skillet to fry an egg with lacy golden edges."
    },
    "SCRAMBLE": {
        "ipa": "ˈskræm.bəl",
        "pos": "verb",
        "definition": "To beat egg whites and yolks together and stir gently in a warm pan until soft curds form.",
        "etymology": "Late-16th-century English verb ('to clamber or mix hastily'); culinary sense 'scrambled eggs' was established in American cookbooks by the 1860s.",
        "sentence": "Whisk a splash of milk into the bowl before you scramble the eggs over low heat."
    },
    "CHOW": {
        "ipa": "tʃaʊ",
        "pos": "noun",
        "definition": "Informal shorthand for a Chow Chow, the sturdy lion-maned dog breed originating in northern China.",
        "etymology": "Shortened from Chow Chow (late 19th-century Canton trade pidgin term applied to curiosities and dogs aboard clipper ships).",
        "sentence": "Though 'chow' also means dinner, at the dog park a fluffy cinnamon-coated chow trotted happily beside its owner."
    },
    "DOODLE": {
        "ipa": "ˈduː.dəl",
        "pos": "noun",
        "definition": "Informal catch-all nickname for popular poodle crossbreeds such as Goldendoodles, Labradoodles, and Bernedoodles.",
        "etymology": "Clipped from Labradoodle (coined in 1989 by Australian breeder Wally Conron blending Labrador + Poodle).",
        "sentence": "Curly-coated and friendly, our neighbor's energetic golden doodle greets everyone on the morning walk."
    },
    "LAB": {
        "ipa": "læb",
        "pos": "noun",
        "definition": "Affectionate everyday clipping for a Labrador Retriever, one of the world's most popular family and service dog breeds.",
        "etymology": "20th-century shortening of Labrador Retriever, bred from St. John's water dogs in Newfoundland and named after the Labrador Sea.",
        "sentence": "Their yellow lab bounded across the lawn with a tennis ball tucked proudly in his jaws."
    },
    "PIT": {
        "ipa": "pɪt",
        "pos": "noun",
        "definition": "Informal shorthand for an American Pit Bull Terrier or pit-bull-type dog.",
        "etymology": "Clipped from pit bull (19th-century Anglo-American terrier lineage).",
        "sentence": "Curled up in a sunny patch on the living-room rug, the sweet rescue pit wagged his tail in his sleep."
    },
    "EAGLE": {
        "ipa": "ˈiː.ɡəl",
        "pos": "noun",
        "definition": "The American bald eagle depicted on the obverse of the Great Seal on the back of a U.S. one-dollar bill.",
        "etymology": "From Old French aigle, from Latin aquila; adopted as the centerpiece of the Great Seal of the United States in June 1782.",
        "sentence": "Flip over a U.S. dollar bill to spot the bald eagle clutching an olive branch and thirteen arrows."
    },
    "EYE": {
        "ipa": "aɪ",
        "pos": "noun",
        "definition": "The Eye of Providence gleaming inside a radiant triangle atop the unfinished pyramid on the reverse of a U.S. one-dollar bill.",
        "etymology": "From Old English ēage; proposed by Pierre Eugène du Simitière in 1776 for the Great Seal under the motto Annuit Coeptis.",
        "sentence": "Above the thirteen-step stone tiers on the back of a dollar bill shines the iconic Eye of Providence."
    },
    "PYRAMID": {
        "ipa": "ˈpɪr.ə.mɪd",
        "pos": "noun",
        "definition": "The unfinished thirteen-course stone pyramid engraved on the reverse of the Great Seal on the U.S. one-dollar bill.",
        "etymology": "Via Latin pyramis from Greek pyramis; designed by William Barton in 1782 to symbolize strength and endurance.",
        "sentence": "Count the stone courses of the unfinished pyramid on the dollar bill and you'll find thirteen—one for each original state."
    },
    "WASHINGTON": {
        "ipa": "ˈwɑː.ʃɪŋ.tən",
        "pos": "proper noun",
        "definition": "First U.S. President George Washington, whose Gilbert Stuart portrait has graced the front of the U.S. one-dollar bill since 1869.",
        "etymology": "Old English habitational surname from Washington in Tyne and Wear; immortalized on U.S. $1 notes after Gilbert Stuart's 1796 Athenaeum portrait.",
        "sentence": "Gilbert Stuart's classic portrait of George Washington anchors the center of every U.S. one-dollar bill."
    },
    "ANIME": {
        "ipa": "ˈæn.ɪ.meɪ",
        "pos": "noun (anagram)",
        "definition": "Japanese hand-drawn and computer animation; in today's Purple category, its five letters unscramble cleanly into the U.S. state MAINE.",
        "etymology": "Japanese clipping of animēshon (borrowed from English animation); exact five-letter anagram of Maine (M-A-I-N-E).",
        "sentence": "Rearrange the five letters of anime—A, N, I, M, E—and you sail straight up the coast to the state of Maine."
    },
    "RAN MADLY": {
        "ipa": "ræn ˈmæd.li",
        "pos": "verb phrase (anagram)",
        "definition": "Dashed in frantic haste; in today's Purple category, its eight letters unscramble into the U.S. state MARYLAND.",
        "etymology": "Two-word English phrase (ran + madly) engineered as an exact 8-letter transpositional anagram of M-A-R-Y-L-A-N-D.",
        "sentence": "Ignore the space inside 'ran madly' and shuffle all eight letters to spell the Mid-Atlantic state of Maryland."
    },
    "SAW NOTHING": {
        "ipa": "sɔː ˈnʌθ.ɪŋ",
        "pos": "verb phrase (anagram)",
        "definition": "Claimed zero visual witness; in today's Purple category, its ten letters unscramble into the U.S. state WASHINGTON.",
        "etymology": "Classic ten-letter cryptic-crossword anagram of W-A-S-H-I-N-G-T-O-N—placed playfully beside WASHINGTON and SCRAMBLE on Row 1.",
        "sentence": "Row 1 winks right at us: scramble the ten letters of 'saw nothing' and they reassemble into the state of Washington."
    },
    "TAXES": {
        "ipa": "ˈtæk.sɪz",
        "pos": "noun (anagram)",
        "definition": "Mandatory public levies; in today's Purple category, its five letters unscramble cleanly into the Lone Star State, TEXAS.",
        "etymology": "Plural of tax (from Old French taxer, from Latin taxāre); swapping the E and A turns TAXES into T-E-X-A-S.",
        "sentence": "Swap the two vowels inside taxes and civic levies transform immediately into the state of Texas."
    },
    # 2026-12-02 (Puzzle #1270)
    "AGAIN": {
        "ipa": "əˈɡɛn",
        "pos": "adverb",
        "definition": "One more time; repeating an action or musical passage from the beginning.",
        "etymology": "From Old English ongeagn ('in the opposite direction, back, once more').",
        "sentence": "Smiling from the podium, the choir director tapped her baton and asked the sopranos to sing the chorus again."
    },
    "ANEW": {
        "ipa": "əˈnuː",
        "pos": "adverb",
        "definition": "Over from the start, often in a fresh or renewed way.",
        "etymology": "Middle English a-newe, from Old English of nīowe ('of new, freshly').",
        "sentence": "After clearing the workbench, the carpenter sketched the cabinet measurements anew on clean paper."
    },
    "ONCE MORE": {
        "ipa": "wʌns mɔːr",
        "pos": "adverbial phrase",
        "definition": "A single additional time; from the top—as in 'Once more, with feeling!'",
        "etymology": "Idiomatic English pairing of once (Old English ānes) and comparative more (Old English māra).",
        "sentence": "Before curtain call, the cast ran through the opening dance number once more from the top."
    },
    "OVER": {
        "ipa": "ˈoʊ.vɚ",
        "pos": "adverb",
        "definition": "Again from the start, as in 'start over' or 'do it over'.",
        "etymology": "From Old English ofer ('above, across, beyond'); iterative sense ('again from the beginning') dates to the 16th century.",
        "sentence": "When a stray breeze scattered the cards, they laughed and dealt the hand over from the top."
    },
    "BIRDBATH": {
        "ipa": "ˈbɝːd.bæθ",
        "pos": "noun",
        "definition": "A shallow water-filled basin set on a pedestal in a yard or garden for songbirds to drink and bathe.",
        "etymology": "Early-19th-century compound of bird + bath, popularized in residential lawn design during the Victorian garden movement.",
        "sentence": "Two robins splashed happily in the stone birdbath beside the back porch."
    },
    "HAMMOCK": {
        "ipa": "ˈhæm.ək",
        "pos": "noun",
        "definition": "A suspended sling of canvas, cord, or netting slung between two backyard trees or posts for relaxing.",
        "etymology": "Via Spanish hamaca from Taíno (Arawakan) hamaka ('fish-net, hanging bed'), recorded by Columbus in the Caribbean in 1492.",
        "sentence": "On sunny Saturday afternoons, she stretches out with a paperback in the backyard hammock."
    },
    "HOSE": {
        "ipa": "hoʊz",
        "pos": "noun",
        "definition": "A flexible rubber or vinyl garden tube attached to an outdoor spigot for watering lawns and flowerbeds.",
        "etymology": "From Old English hosa ('tubular leg covering'); transferred in the 15th century to flexible leather and rubber water pipes.",
        "sentence": "He coiled the green garden hose neatly beside the patio faucet after watering the tomatoes."
    },
    "SHED": {
        "ipa": "ʃɛd",
        "pos": "noun",
        "definition": "A small, single-story backyard outbuilding used for storing lawnmowers, pots, and garden tools.",
        "etymology": "15th-century variant of shade (Old English sceadu), originally referring to a light shelter offering shade from weather.",
        "sentence": "All our rakes, trowels, and sunflower seeds stay tidy inside the cedar garden shed."
    },
    "BALLOON": {
        "ipa": "bəˈluːn",
        "pos": "noun",
        "definition": "The large fabric envelope filled with heated air that provides buoyant lift to a hot air balloon.",
        "etymology": "From French ballon and Italian pallone ('large ball'), augmentative of palla ('ball'); Montgolfier brothers launched the first hot air flight in 1783.",
        "sentence": "At sunrise, crews spread the colorful nylon balloon across the meadow before inflating the envelope."
    },
    "BASKET": {
        "ipa": "ˈbæs.kɪt",
        "pos": "noun",
        "definition": "The woven wicker passenger gondola suspended beneath the envelope of a hot air balloon.",
        "etymology": "Middle English basket (13th century); wicker remains standard in balloon gondolas for its light weight and springy landings.",
        "sentence": "Passengers stepped over the rim into the woven wicker basket as the pilot checked the gauges."
    },
    "BURNER": {
        "ipa": "ˈbɝː.nɚ",
        "pos": "noun",
        "definition": "The liquid-propane heating unit mounted above a hot air balloon's basket that sends jets of flame into the envelope.",
        "etymology": "Agent noun from Middle English bernen ('to burn'); modern propane balloon burners were pioneered by Ed Yost in 1960.",
        "sentence": "With a gentle pull on the blast valve, the propane burner roared to life and lifted us above the treetops."
    },
    "SANDBAGS": {
        "ipa": "ˈsænd.bæɡz",
        "pos": "noun",
        "definition": "Canvas pouches of sand hung along a balloon basket as ballast, released gradually to gain altitude or steady mooring.",
        "etymology": "Compound of sand + bags; balloonists adopted measured sand ballast in the late 18th century to fine-tune buoyancy.",
        "sentence": "Traditional balloon crews hook canvas sandbags around the rim to keep the craft anchored during inflation."
    },
    "LOTION": {
        "ipa": "ˈloʊ.ʃən",
        "pos": "noun",
        "definition": "A smooth moisturizing skin cream; opens with 'LOT' (a surveyed piece or parcel of land).",
        "etymology": "From Latin lōtiō ('a washing'), from lavāre ('to wash'); here disguising the initial land-unit substring LOT.",
        "sentence": "Though lotion leads off a cheeky movie-quote decoy on Row 1, its opening three letters spell 'lot'—a piece of land."
    },
    "PARCELLS": {
        "ipa": "pɑːrˈsɛlz",
        "pos": "proper noun",
        "definition": "Surname of Hall of Fame NFL head coach Bill Parcells ('The Big Tuna'); opens with 'PARCEL' (a distinct tract of land).",
        "etymology": "Anglo-Norman surname derived from Old French parcele ('small piece or plot of land'), from Latin particula.",
        "sentence": "Football fans recognize Hall of Fame coach Bill Parcells, whose surname begins with 'parcel'—a surveyed piece of land."
    },
    "PLOTZ": {
        "ipa": "plɑːts",
        "pos": "verb",
        "definition": "Informal Yiddish-derived verb meaning to burst with emotion or collapse from surprise; opens with 'PLOT' (a measured piece of land).",
        "etymology": "Borrowed from Yiddish platsn ('to burst, crack, explode'), cognate with German platzen; starts with land noun PLOT.",
        "sentence": "My grandmother nearly had to sit down before she could plotz with joy—and notice 'plotz' starts right with a 'plot' of land."
    },
    "TRACTOR": {
        "ipa": "ˈtræk.tɚ",
        "pos": "noun",
        "definition": "A heavy-duty farm vehicle; opens with 'TRACT' (an expanse or defined stretch of land).",
        "etymology": "Coined from Latin trahere ('to pull, draw'); cleverly bridges rural lawn tools while starting with land noun TRACT.",
        "sentence": "While tractor looks right at home beside the garden shed, its first five letters spell 'tract'—an expanse of land."
    },
    # 2026-12-01 (Puzzle #1269)
    "DVR": {
        "ipa": "ˌdiː.viːˈɑːr",
        "pos": "noun",
        "definition": "A digital video recorder used at home to record and replay broadcast television programs.",
        "etymology": "Late-1990s initialism for Digital Video Recorder, popularized in living rooms alongside TiVo and cable set-top boxes.",
        "sentence": "We set the living-room DVR to record tonight's championship game while we were out at dinner."
    },
    "PC": {
        "ipa": "ˌpiːˈsiː",
        "pos": "noun",
        "definition": "A personal computer designed for everyday individual use on a home desk.",
        "etymology": "Initialism for Personal Computer, cemented in household usage after the 1981 launch of the IBM PC.",
        "sentence": "She upgraded the home office PC with a wider monitor for comfortable morning reading and photo editing."
    },
    "TABLET": {
        "ipa": "ˈtæb.lət",
        "pos": "noun",
        "definition": "A flat, portable touchscreen computing device used for reading, browsing, and streaming.",
        "etymology": "From Old French tablete ('small flat slab or writing pad'), diminutive of table; modern touchscreen sense surged in the 2000s.",
        "sentence": "Every morning over coffee, he opens the daily word puzzle right on his kitchen tablet."
    },
    "TV": {
        "ipa": "ˌtiːˈviː",
        "pos": "noun",
        "definition": "A television set for receiving and displaying broadcast or streamed video at home.",
        "etymology": "Mid-20th-century abbreviation of television (coined in 1900 from Greek tēle 'far' + Latin vīsiō 'sight').",
        "sentence": "Friends gathered around the family room TV to watch the classic holiday film together."
    },
    "CD": {
        "ipa": "ˌsiːˈdiː",
        "pos": "noun",
        "definition": "A compact disc: a thin, shiny, circular optical disc with a center spindle hole.",
        "etymology": "1982 initialism for Compact Disc, co-developed by Philips and Sony to store digital audio optically.",
        "sentence": "Lift a classic audio CD by its outer rim and center hole to keep fingerprints off the reflective surface."
    },
    "LP": {
        "ipa": "ˌɛlˈpiː",
        "pos": "noun",
        "definition": "A full-length 12-inch vinyl phonograph record with a small hole punched at the center for a turntable spindle.",
        "etymology": "1948 initialism for Long Play (or Long-Playing microgroove record), introduced by Columbia Records at 33⅓ RPM.",
        "sentence": "He slipped the vintage jazz LP onto the turntable spindle and lowered the stylus gently."
    },
    "SEQUIN": {
        "ipa": "ˈsiː.kwɪn",
        "pos": "noun",
        "definition": "A tiny, shiny, flat circular spangle pierced with a center stitching hole for sewing onto garments.",
        "etymology": "From French sequin, from Italian zecchino—a flat gold Venetian coin minted at la Zecca ('the mint'), from Arabic sikka ('minting die').",
        "sentence": "Each shimmering sequin has a tiny hole right through the middle so thread can anchor it to the fabric."
    },
    "WASHER": {
        "ipa": "ˈwɑː.ʃɚ",
        "pos": "noun",
        "definition": "A flat metal or rubber ring with a hole in the center, placed beneath a nut or bolt head to distribute pressure.",
        "etymology": "14th-century hardware term of uncertain origin; possibly linked to Anglo-Norman wasche or dialectal sense of a cushioning ring.",
        "sentence": "Slip a flat steel washer onto the bolt first so tightening the nut won't mar the wooden frame."
    },
    "NME": {
        "ipa": "ˌɛn.ɛmˈiː",
        "pos": "gramogram",
        "definition": "Three alphabet letters (N-M-E) whose spoken names sound identical to the English noun 'enemy'.",
        "etymology": "Classic letter-sound rebus (gramogram) pairing the English letter names en + em + ee (/ˈɛn.ə.mi/); also famous as British music magazine NME.",
        "sentence": "Read the three letters of NME aloud quickly—N, M, E—and you'll hear the word 'enemy' ring clear."
    },
    "NV": {
        "ipa": "ˌɛnˈviː",
        "pos": "gramogram",
        "definition": "Two alphabet letters (N-V) whose spoken names sound identical to the English word 'envy'.",
        "etymology": "Phonetic letter-name homophone (en + vee -> /ˈɛn.vi/), cleverly disguised on the grid as Nevada's postal code.",
        "sentence": "Though NV looks like Nevada's state code, reading N-V out loud reveals the word 'envy'."
    },
    "QT": {
        "ipa": "ˌkjuːˈtiː",
        "pos": "gramogram",
        "definition": "Two alphabet letters (Q-T) whose spoken names sound identical to the affectionate noun 'cutie'.",
        "etymology": "Playful phonetic initialism (cue + tee -> /ˈkjuː.ti/), distinct from the older 19th-century slang 'on the Q.T.' ('on the quiet').",
        "sentence": "Say the letters QT aloud—Q, T—and they chime right into the cheerful word 'cutie'."
    },
    "XL": {
        "ipa": "ˌɛksˈɛl",
        "pos": "gramogram",
        "definition": "Two alphabet letters (X-L) whose spoken names sound identical to the English verb 'excel'.",
        "etymology": "Garment-tag abbreviation for Extra Large (from Roman numeral XL = 40), repurposed phonetically as ex + el (/ɪkˈsɛl/).",
        "sentence": "Beyond sizing sweaters, saying XL out loud gives you the encouraging verb 'excel'."
    },
    "BEAN": {
        "ipa": "biːn",
        "pos": "noun",
        "definition": "Precedes 'town' in 'Beantown', the classic affectionate nickname for Boston, Massachusetts.",
        "etymology": "From Old English bēan; Boston's 'Beantown' moniker grew from colonial molasses-baked beans and 1890s baseball journalism.",
        "sentence": "Add 'town' after bean and you land straight in historic Beantown—Boston, Massachusetts."
    },
    "CHI": {
        "ipa": "ʃaɪ",
        "pos": "prefix",
        "definition": "Precedes '-Town' in 'Chi-Town', the beloved colloquial nickname for Chicago, Illinois.",
        "etymology": "Clipped first syllable of Chicago (pronounced /ʃaɪ/), derived from Miami-Illinois shikaakwa ('wild onion/leek').",
        "sentence": "Pair Chi with 'Town' and you get Chi-Town, the unmistakable shorthand for Chicago."
    },
    "MO": {
        "ipa": "moʊ",
        "pos": "prefix",
        "definition": "Precedes 'town' in 'Motown', the iconic musical and industrial nickname for Detroit, Michigan.",
        "etymology": "Portmanteau of Motor + town, coined by Berry Gordy Jr. in 1959 to salute Detroit as the Motor City.",
        "sentence": "While MO tempts a Missouri state-code guess, adding 'town' unlocks Detroit's legendary Motown."
    },
    "TINSEL": {
        "ipa": "ˈtɪn.səl",
        "pos": "noun",
        "definition": "Precedes 'town' in 'Tinseltown', the glittering nickname for Hollywood, California.",
        "etymology": "From Middle French estincelle ('spark, sparkle'), from Latin scintilla; 'Tinseltown' evokes Hollywood glamour.",
        "sentence": "Though tinsel sparkles beside sequin, placing it before 'town' reveals Hollywood's nickname, Tinseltown."
    },
    # 2026-11-30 (Puzzle #1268)
    "HAWK": {
        "ipa": "hɔːk",
        "pos": "verb",
        "definition": "To offer goods aggressively or loudly for sale in public, as a street vendor.",
        "etymology": "Back-formation from hawker (16th century, from Middle Low German höker, 'itinerant peddler'), unrelated to the bird of prey.",
        "sentence": "Vendors lined the stadium walkway to hawk team scarves and roasted peanuts before kickoff."
    },
    "MOVE": {
        "ipa": "muːv",
        "pos": "verb",
        "definition": "To sell or clear inventory and merchandise in commerce.",
        "etymology": "From Anglo-Norman mover, from Latin movēre ('to set in motion'); commercial sense 'to sell off stock' dates to the late 19th century.",
        "sentence": "Lowering prices by twenty percent helped the dealership move last year's remaining sedans."
    },
    "PEDDLE": {
        "ipa": "ˈpɛd.əl",
        "pos": "verb",
        "definition": "To travel from place to place selling small goods or wares.",
        "etymology": "Back-formation in the 16th century from Middle English pedlere ('itinerant seller carrying wares in a basket/ped').",
        "sentence": "Before opening a brick-and-mortar shop, he used to peddle handmade leather belts at weekend craft fairs."
    },
    "VEND": {
        "ipa": "vɛnd",
        "pos": "verb",
        "definition": "To offer merchandise, snacks, or goods for sale, either personally or via machine.",
        "etymology": "From French vendre, from Latin vendere, contraction of vēnum dare ('to put up for sale').",
        "sentence": "Food trucks require a municipal permit to vend hot lunches along downtown plazas."
    },
    "CITY": {
        "ipa": "ˈsɪt.i",
        "pos": "noun",
        "definition": "A dedicated metropolitan desk or section of a daily newspaper covering local urban news.",
        "etymology": "From Old French cité, from Latin cīvitās ('citizenship, community, city').",
        "sentence": "Reporters on the city desk stayed past midnight covering the transit board vote."
    },
    "OPINION": {
        "ipa": "əˈpɪn.jən",
        "pos": "noun",
        "definition": "The editorial, column, and letters-to-the-editor section of a newspaper.",
        "etymology": "From Old French opinion, from Latin opīniō ('belief, conjecture'), from opīnārī ('to think, judge').",
        "sentence": "Every Sunday morning, she turns straight to the opinion pages over her first cup of coffee."
    },
    "SPORTS": {
        "ipa": "spɔːrts",
        "pos": "noun",
        "definition": "The newspaper section devoted to athletic competitions, box scores, and player profiles.",
        "etymology": "Shortened from Middle English disport ('pastime, recreation'), from Old French desporter ('to carry away, amuse').",
        "sentence": "He unfolded the sports section at the breakfast table to check last night's baseball standings."
    },
    "STYLE": {
        "ipa": "staɪl",
        "pos": "noun",
        "definition": "The newspaper feature section covering fashion, culture, design, and modern living.",
        "etymology": "From Old French stile, from Latin stilus ('writing instrument, manner of expression').",
        "sentence": "The Sunday style section profiled emerging independent designers from Brooklyn and Milan."
    },
    "BANDIT": {
        "ipa": "ˈbæn.dɪt",
        "pos": "noun",
        "definition": "An outlaw or highway robber stereotypically depicted wearing a dark cloth mask across the eyes.",
        "etymology": "From Italian bandito ('proscribed outlaw'), past participle of bandire ('to banish').",
        "sentence": "Silent Western films immortalized the masked stagecoach bandit riding across the desert canyon."
    },
    "RACCOON": {
        "ipa": "ræˈkuːn",
        "pos": "noun",
        "definition": "A nocturnal North American mammal (Procyon lotor) famous for the black fur mask around its eyes.",
        "etymology": "Borrowed in early 17th-century Virginia English from Powhatan (Algonquian) aroughcun ('one who rubs, scrubs, and scratches with its hands').",
        "sentence": "With its ringed tail and dark bandit eye mask, the raccoon is unmistakable under a porch light."
    },
    "ROBIN": {
        "ipa": "ˈrɑː.bɪn",
        "pos": "proper noun",
        "definition": "Batman's acrobatic young crime-fighting partner in DC Comics, recognizable by his black domino eye mask.",
        "etymology": "Created in 1940 by Bob Kane, Bill Finger, and Jerry Robinson, inspired by Robin Hood and the American robin's red breast.",
        "sentence": "Though 'robin' tempts a bird pairing with swan and hawk, today it nods to Gotham's domino-masked Robin."
    },
    "ZORRO": {
        "ipa": "ˈzɔːr.oʊ",
        "pos": "proper noun",
        "definition": "The swashbuckling fictional Californio vigilante Don Diego de la Vega, clad in a black cape, hat, and eye mask.",
        "etymology": "Spanish zorro ('fox'), created by pulp writer Johnston McCulley in his 1919 story The Curse of Capistrano.",
        "sentence": "Behind his black silk eye mask, Zorro defended common villagers and carved his signature 'Z'."
    },
    "DUMPSTER": {
        "ipa": "ˈdʌmp.stɚ",
        "pos": "noun",
        "definition": "A large metal waste container; precedes 'dive' in the phrase 'dumpster dive' (scavenging discarded items).",
        "etymology": "Originally a 1936 trademark of Dempster Brothers, blending dump + surname Dempster.",
        "sentence": "Thrifty college students often dumpster dive behind dormitories during spring move-out week."
    },
    "SCUBA": {
        "ipa": "ˈskuː.bə",
        "pos": "noun",
        "definition": "Underwater breathing gear; precedes 'dive' in the phrase 'scuba dive'.",
        "etymology": "1952 acronym coined by Christian J. Lambertsen for 'Self-Contained Underwater Breathing Apparatus'.",
        "sentence": "Travelers flock to Belize's barrier reef to scuba dive alongside sea turtles and eagle rays."
    },
    "STAGE": {
        "ipa": "steɪdʒ",
        "pos": "noun",
        "definition": "A raised concert platform; precedes 'dive' in 'stage dive' (leaping from a concert stage onto the crowd).",
        "etymology": "From Old French estage ('story of a building, platform'), from Vulgar Latin *staticum.",
        "sentence": "Midway through the encore, the punk frontman took a running leap for a fearless stage dive."
    },
    "SWAN": {
        "ipa": "swɑːn",
        "pos": "noun",
        "definition": "A graceful waterbird; precedes 'dive' in 'swan dive' (an arched, arms-outstretched header into water).",
        "etymology": "From Old English swan, from Proto-Germanic *swanaz ('singer/sounder').",
        "sentence": "With arms spread wide like wings, the diver launched off the ten-meter platform in a textbook swan dive."
    },
    # 2026-11-29 (Puzzle #1267)
    "BEAR CRAWL": {
        "ipa": "ˈbɛr ˌkrɔːl",
        "pos": "noun",
        "definition": "A full-body calisthenic exercise performed by moving forward on hands and feet with knees hovering off the floor.",
        "etymology": "Compound of bear (Old English bera) + crawl (Middle English craulen), descriptive of quadrupedal locomotion.",
        "sentence": "The coach had the team warm up with twenty yards of low bear crawls across the turf."
    },
    "BURPEE": {
        "ipa": "ˈbɝː.pi",
        "pos": "noun",
        "definition": "A vigorous four-count bodyweight exercise combining a squat, plank thrust, push-up, and vertical jump.",
        "etymology": "Named after American physiologist Royal H. Burpee, who invented a gentler four-count fitness test at Columbia University in 1939.",
        "sentence": "Nothing elevates your heart rate faster during a morning circuit than a set of ten burpees."
    },
    "CRUNCH": {
        "ipa": "krʌntʃ",
        "pos": "noun",
        "definition": "A classic abdominal bodyweight exercise in which the upper torso curls slightly upward from a supine position.",
        "etymology": "Imitative origin (19th century); adopted in 1970s–80s fitness culture for the compact abdominal curl.",
        "sentence": "Controlled abdominal crunches target the rectus abdominis without straining the lower back."
    },
    "MOUNTAIN CLIMBER": {
        "ipa": "ˈmaʊn.tən ˈklaɪ.mɚ",
        "pos": "noun",
        "definition": "A dynamic plank-position bodyweight exercise in which knees are driven rapidly and alternately toward the chest.",
        "etymology": "Compound of mountain + climber, likening the alternating knee drive on the floor to scaling a steep peak.",
        "sentence": "Thirty seconds of brisk mountain climbers finished off the bodyweight cardio round."
    },
    "CENT": {
        "ipa": "sɛnt",
        "pos": "noun",
        "definition": "A coin worth one-hundredth of a dollar; used idiomatically ('not one red cent') to mean the tiniest amount or whit.",
        "etymology": "From Latin centum ('hundred'); coined in American English via the Coinage Act of 1792.",
        "sentence": "He vowed he wouldn't pay a single cent extra for hidden administrative fees."
    },
    "FARTHING": {
        "ipa": "ˈfɑːr.ðɪŋ",
        "pos": "noun",
        "definition": "A former British bronze coin worth a quarter of an old penny; figuratively, a negligible amount or whit ('not care a brass farthing').",
        "etymology": "From Old English fēorðing ('fourth part'), from fēorða ('fourth').",
        "sentence": "In Victorian novels, 'not worth a brass farthing' meant something lacked even a whit of value."
    },
    "PITTANCE": {
        "ipa": "ˈpɪt.əns",
        "pos": "noun",
        "definition": "A very small, meager, or inadequate amount, allowance, or remuneration.",
        "etymology": "From Old French pitance ('monastic portion of food, pious donation'), related to Latin pietās.",
        "sentence": "The antique desk had been bought at a flea market for a mere pittance decades ago."
    },
    "SOU": {
        "ipa": "suː",
        "pos": "noun",
        "definition": "A former French coin of tiny value (five centimes); used in English idioms ('not have a sou') for the smallest imaginable sum or whit.",
        "etymology": "From French sou, from Late Latin solidus ('gold coin', originally 'solid').",
        "sentence": "When the young painter arrived in Paris, he barely had a sou to his name."
    },
    "BELCHER": {
        "ipa": "ˈbɛl.tʃɚ",
        "pos": "proper noun",
        "definition": "The surname of Bob, Linda, Tina, Gene, and Louise—the burger-flipping cartoon family on Bob's Burgers.",
        "etymology": "English surname of Anglo-Norman origin (bel chere, 'fair countenance, good cheer'); chosen by creator Loren Bouchard as a pun.",
        "sentence": "The Belcher family runs a seaside burger restaurant beneath their apartment on Bob's Burgers."
    },
    "GRIFFIN": {
        "ipa": "ˈɡrɪf.ɪn",
        "pos": "proper noun",
        "definition": "The surname of Peter, Lois, Meg, Chris, Stewie, and Brian—the Rhode Island cartoon family on Family Guy.",
        "etymology": "From Latin gryphus / Greek γρύψ (grýps, the lion-eagle beast); used as a Welsh-English surname.",
        "sentence": "Though 'griffin' tempts a mythical-beast pairing with manticore, today it nods to Quahog's Griffin family."
    },
    "HILL": {
        "ipa": "hɪl",
        "pos": "proper noun",
        "definition": "The surname of Hank, Peggy, and Bobby—the Arlen, Texas propane-loving cartoon family on King of the Hill.",
        "etymology": "Topographic English surname from Old English hyll ('hill').",
        "sentence": "Hank Hill prides himself on selling propane and propane accessories in Arlen, Texas."
    },
    "SIMPSON": {
        "ipa": "ˈsɪmp.sən",
        "pos": "proper noun",
        "definition": "The surname of Homer, Marge, Bart, Lisa, and Maggie—television's longest-running animated family on The Simpsons.",
        "etymology": "Patronymic English and Scottish surname meaning 'son of Sim (Simon)'; creator Matt Groening noted it sounded like 'son of a simp'.",
        "sentence": "Since 1989, the Simpson family of 742 Evergreen Terrace has anchored prime-time animation."
    },
    "DEMEANING": {
        "ipa": "dɪˈmiː.nɪŋ",
        "pos": "adjective",
        "definition": "Causing someone to lose dignity or respect; ends with 'MEANING', a synonym for the main idea.",
        "etymology": "From prefix de- + mean (Old English gemǣne, 'common, lowly'), blended with demeanour; ends in 'meaning'.",
        "sentence": "Look past the harsh tone of 'demeaning' and its final seven letters spell 'meaning'—the main idea."
    },
    "DISAPPOINT": {
        "ipa": "ˌdɪs.əˈpɔɪnt",
        "pos": "verb",
        "definition": "To fail to fulfill the hopes or expectations of someone; ends with 'POINT', a synonym for the main idea.",
        "etymology": "From Middle French desapointer ('to undo an appointment, remove from office'); ends in 'point'.",
        "sentence": "Strip away the opening letters of 'disappoint' and you get straight to the 'point'."
    },
    "MANTICORE": {
        "ipa": "ˈmæn.tɪ.kɔːr",
        "pos": "noun",
        "definition": "A legendary Persian monster with a lion's body, human head, and scorpion/spined tail; ends with 'CORE', a synonym for the main idea.",
        "etymology": "From Latin mantichora, from Greek μαντιχώρας, borrowing Old Persian *martiya-khvāra ('man-eater'); ends in 'core'.",
        "sentence": "Resist pairing 'manticore' with griffin—its final four letters reveal the 'core' of the matter."
    },
    "ZOOLOGIST": {
        "ipa": "zoʊˈɑː.lə.dʒɪst",
        "pos": "noun",
        "definition": "A scientist who studies animals and wildlife biology; ends with 'GIST', a synonym for the main idea.",
        "etymology": "From Neo-Latin zōologia (Greek ζῷον zôion 'animal' + -λογία -logia 'study') + -ist; ends in 'gist'.",
        "sentence": "Hidden right at the tail end of 'zoologist' is 'gist'—the central takeaway or main idea."
    },
    # 2026-11-28 (Puzzle #1266)
    "BLAST": {
        "ipa": "blæst",
        "pos": "interjection",
        "definition": "A mild, old-fashioned exclamation expressing annoyance or frustration.",
        "etymology": "From Old English blǣst ('blowing, breeze'), used as a mild curse ('blast it!') since the 17th century.",
        "sentence": "\"Blast!\" muttered the detective when he realized the last ferry had just pulled away from the dock."
    },
    "DARN": {
        "ipa": "dɑːrn",
        "pos": "interjection",
        "definition": "A polite minced oath substituting for 'damn' to express mild disappointment.",
        "etymology": "Late 18th-century New England euphemistic alteration of 'damn', influenced by the verb darn ('to mend').",
        "sentence": "\"Aw, darn,\" she laughed after missing the putt by less than an inch."
    },
    "FUDGE": {
        "ipa": "fʌdʒ",
        "pos": "interjection",
        "definition": "A family-friendly minced oath used in place of a stronger expletive when something goes awry.",
        "etymology": "Attested since the 18th century as an exclamation of annoyance or nonsense, predating the chocolate confection.",
        "sentence": "\"Oh, fudge!\" he exclaimed upon realizing he had left his umbrella on the morning train."
    },
    "NUTS": {
        "ipa": "nʌts",
        "pos": "interjection",
        "definition": "A casual, good-natured expression of disappointment, defiance, or frustration.",
        "etymology": "20th-century American slang exclamation; famously uttered by Gen. Anthony McAuliffe during the 1944 Battle of the Bulge.",
        "sentence": "\"Aw, nuts—the bakery just sold its very last cinnamon roll,\" he sighed."
    },
    "BORDER": {
        "ipa": "ˈbɔːr.dɚ",
        "pos": "noun",
        "definition": "The outer edge, margin, or boundary line of a surface, region, or design.",
        "etymology": "From Old French bordure, from Frankish *bord ('side, edge').",
        "sentence": "Wild marigolds formed a bright golden border along the outer edge of the vegetable garden."
    },
    "HEM": {
        "ipa": "hɛm",
        "pos": "noun",
        "definition": "The finished edge or border of a piece of cloth or garment folded back and sewn down; also to surround an edge.",
        "etymology": "From Old English hemm ('border, edge of cloth'), from Proto-Germanic *hammaz.",
        "sentence": "The tailor neatly pressed the lower hem of the wool coat so the edge hung perfectly straight."
    },
    "RIM": {
        "ipa": "rɪm",
        "pos": "noun",
        "definition": "The upper or outer curved edge of a circular or hollow object such as a cup, canyon, or wheel.",
        "etymology": "From Old English rima ('edge, border, coast'), of Germanic origin.",
        "sentence": "Hikers paused along the south rim of the canyon to watch sunrise illuminate the red rock walls."
    },
    "SKIRT": {
        "ipa": "skɝːt",
        "pos": "verb / noun",
        "definition": "An outer edge or periphery, or to pass along the border or edge of an area.",
        "etymology": "From Old Norse skyrta ('shirt'); developed the sense 'border, outlying edge' in Middle English (as in 'outskirts').",
        "sentence": "The narrow gravel trail skirts the eastern edge of the meadow before climbing into the pines."
    },
    "BAR": {
        "ipa": "bɑːr",
        "pos": "noun",
        "definition": "A classic rectangular emblem (single, double, or triple BAR) spinning on mechanical and video slot machine reels.",
        "etymology": "Originated from the Bell-Fruit Gum Company's rectangular stick-of-gum logo on early 20th-century fruit machines.",
        "sentence": "Lining up three triple-bar symbols across the center payline triggered a cascade of coins."
    },
    "BELL": {
        "ipa": "bɛl",
        "pos": "noun",
        "definition": "An iconic golden bell symbol on slot machines, honoring Charles Fey's original 1895 'Liberty Bell' machine.",
        "etymology": "From Old English belle; immortalized in gaming history by San Francisco mechanic Charles Fey's Liberty Bell slot.",
        "sentence": "The golden bell remains one of the oldest symbols on a slot machine, dating back to 1895."
    },
    "CHERRY": {
        "ipa": "ˈtʃɛr.i",
        "pos": "noun",
        "definition": "A bright red pair-of-cherries fruit icon on traditional slot machine reels, historically paying out even on a single symbol.",
        "etymology": "From Old Northern French cherise (Latin cerasum); introduced on early fruit-gum vending slot reels around 1907.",
        "sentence": "Even a single red cherry on the leftmost reel usually returns a small payout on classic slots."
    },
    "SEVEN": {
        "ipa": "ˈsɛv.ən",
        "pos": "noun",
        "definition": "The lucky numeral '7'—typically emblazoned in red—representing the top jackpot symbol on classic three-reel slot machines.",
        "etymology": "From Old English seofon; long revered in Western folklore as a lucky number and adopted for top slot jackpots.",
        "sentence": "Three blazing red sevens snapped onto the center line to hit the machine's grand jackpot."
    },
    "FOOD": {
        "ipa": "fuːd",
        "pos": "noun",
        "definition": "Traditional African American Southern cuisine when paired in the phrase 'soul food'.",
        "etymology": "From Old English fōda; the term 'soul food' emerged in the mid-1960s alongside soul music to celebrate Black culinary heritage.",
        "sentence": "Collard greens, cornbread, and candied yams are beloved staples of classic Southern soul food."
    },
    "MATE": {
        "ipa": "meɪt",
        "pos": "noun",
        "definition": "A person ideally suited to another in temperament and spirit when paired in 'soul mate'.",
        "etymology": "From Middle Low German māt ('companion'); 'soulmate' was first popularized in English by Samuel Taylor Coleridge in an 1822 letter.",
        "sentence": "After forty years of marriage and shared adventures, she still called him her truest soul mate."
    },
    "MUSIC": {
        "ipa": "ˈmjuː.zɪk",
        "pos": "noun",
        "definition": "The expressive American popular genre blending gospel, rhythm and blues, and jazz in 'soul music'.",
        "etymology": "From Ancient Greek μουσική (mousikḗ); 'soul music' crystallized in the late 1950s and 1960s via Stax, Motown, and Atlantic artists.",
        "sentence": "Aretha Franklin, Otis Redding, and Sam Cooke defined the golden era of American soul music."
    },
    "PATCH": {
        "ipa": "pætʃ",
        "pos": "noun",
        "definition": "A small, neat tuft of facial hair grown just beneath the center of the lower lip in 'soul patch'.",
        "etymology": "Coined in 1950s–60s jazz culture (originally 'soul-patch') because Dizzy Gillespie and bebop trumpeters wore the tuft to cushion mouthpieces.",
        "sentence": "Jazz trumpeter Dizzy Gillespie popularized the chin tuft known ever since as a soul patch."
    },
    # 2026-11-27 (Puzzle #1265)
    "BRUSH": {
        "ipa": "brʌʃ",
        "pos": "verb",
        "definition": "To touch lightly and briefly in passing.",
        "etymology": "From Old French broisse ('brush'), used figuratively as a verb for light grazing contact since the 15th century.",
        "sentence": "The willow branches brushed gently against the cabin window in the evening breeze."
    },
    "GRAZE": {
        "ipa": "ɡreɪz",
        "pos": "verb",
        "definition": "To touch or scrape lightly in passing along a surface.",
        "etymology": "From Old English grasian ('to feed on grass'), extended in the 17th century to projectiles skimming grass or surfaces.",
        "sentence": "The tennis serve grazed the top of the net tape before landing cleanly inside the service box."
    },
    "KISS": {
        "ipa": "kɪs",
        "pos": "verb",
        "definition": "To touch very lightly or barely make contact, as billiard balls or curling stones.",
        "etymology": "From Old English cyssan ('to kiss'), of Proto-Germanic origin; used for gentle mechanical or sporting contact since the 16th century.",
        "sentence": "The cue ball kissed the edge of the eight ball and rolled softly into the corner pocket."
    },
    "SKIM": {
        "ipa": "skɪm",
        "pos": "verb",
        "definition": "To glide or pass lightly and swiftly just over or barely touching a surface.",
        "etymology": "From Middle English skimmen, from Old French escumer ('to remove scum/foam'), evolving to mean gliding across a surface.",
        "sentence": "Swallows skimmed effortlessly across the mirror-still surface of the pond at dusk."
    },
    "LEOPARDESS": {
        "ipa": "ˈlɛp.ɚ.dɛs",
        "pos": "noun",
        "definition": "A female leopard.",
        "etymology": "From Old French leopart (Latin leopardus, Greek λεόπαρδος) + feminine suffix -ess.",
        "sentence": "The watchful leopardess rested high in the acacia branches while keeping sight of her cubs below."
    },
    "PEAHEN": {
        "ipa": "ˈpiː.hɛn",
        "pos": "noun",
        "definition": "An adult female peafowl, counterpart to the male peacock.",
        "etymology": "From Middle English pehenne, compound of Old English pēa ('peafowl', from Latin pāvō) + henn ('female bird').",
        "sentence": "Unlike the iridescent blue peacock, the peahen wears mottled brown plumage for nesting camouflage."
    },
    "QUEEN": {
        "ipa": "kwiːn",
        "pos": "noun",
        "definition": "A reproductive female in a social insect colony (bees, ants) or an unspayed adult female cat.",
        "etymology": "From Old English cwēn ('queen, female ruler, woman'), from Proto-Indo-European *gʷḗn ('woman').",
        "sentence": "Among pedigree cat breeders, an unspayed adult female feline is officially called a queen."
    },
    "VIXEN": {
        "ipa": "ˈvɪk.sən",
        "pos": "noun",
        "definition": "An adult female fox.",
        "etymology": "From Middle English fixen (Southern dialect voicing f- to v-), from Old English fyxen ('she-fox'), feminine of fox.",
        "sentence": "At twilight, the red vixen emerged cautiously from her woodland den to forage for her kits."
    },
    "CAMISOLE": {
        "ipa": "ˈkæm.ɪ.soʊl",
        "pos": "noun",
        "definition": "A loose-fitting sleeveless undergarment or top; ends with the foot part 'SOLE'.",
        "etymology": "From French camisole, from Italian camiciola ('little shirt'), diminutive of Late Latin camisia ('shirt').",
        "sentence": "She layered a tailored linen blazer over a lightweight silk camisole—ending neatly in 'sole'."
    },
    "MISTLETOE": {
        "ipa": "ˈmɪs.əl.toʊ",
        "pos": "noun",
        "definition": "An evergreen hemiparasitic plant hung as a winter holiday decoration; ends with the foot part 'TOE'.",
        "etymology": "From Old English misteltān, compound of mistel ('mistletoe') + tān ('twig').",
        "sentence": "Guests laughed beneath the doorway sprig of evergreen mistletoe—whose final letters spell 'toe'."
    },
    "MONARCH": {
        "ipa": "ˈmɑː.nɚk",
        "pos": "noun",
        "definition": "A sovereign head of state or iconic orange-and-black butterfly; ends with the foot part 'ARCH'.",
        "etymology": "From Late Latin monarcha, from Ancient Greek μονάρχης (monárkhēs, 'sole ruler': mónos 'alone' + árkhō 'rule').",
        "sentence": "Though 'monarch' tempts today's royalty trap, its final four letters spell out the 'arch' of a foot."
    },
    "PINWHEEL": {
        "ipa": "ˈpɪn.wiːl",
        "pos": "noun",
        "definition": "A colorful paper or plastic toy with angled vanes that spin in the wind on a stick; ends with the foot part 'HEEL'.",
        "etymology": "American English compound of pin + wheel, attested from the mid-19th century.",
        "sentence": "A gust of ocean breeze set the bright garden pinwheel spinning—hiding 'heel' at the very end."
    },
    "ALICE WALKER": {
        "ipa": "ˈæl.ɪs ˈwɔː.kɚ",
        "pos": "proper noun",
        "definition": "Pulitzer Prize-winning American novelist and poet (b. 1944), celebrated author of the 1982 novel The Color Purple.",
        "etymology": "Given name Alice (Old French Aalis, Germanic Adalheidis) + occupational surname Walker ('cloth fuller').",
        "sentence": "Alice Walker won the 1983 Pulitzer Prize for Fiction for her landmark epistolary novel The Color Purple."
    },
    "FLOWERY LANGUAGE": {
        "ipa": "ˈflaʊ.ɚ.i ˈlæŋ.ɡwɪdʒ",
        "pos": "noun phrase",
        "definition": "Ornate, overly elaborate, or melodramatic writing famously known in literary criticism as 'purple prose'.",
        "etymology": "Calque of Latin purpureus pannus ('purple patch'), coined by the Roman poet Horace in Ars Poetica.",
        "sentence": "Editors call excessively ornate, flowery language 'purple prose' after Horace's ancient phrase 'purple patch'."
    },
    "PRINCE": {
        "ipa": "prɪns",
        "pos": "proper noun",
        "definition": "Iconic Minneapolis musician Prince Rogers Nelson (1958–2016), synonymous with his signature color purple and 1984 masterpiece Purple Rain.",
        "etymology": "From Old French prince, from Latin prīnceps ('first citizen, leader').",
        "sentence": "From his custom guitars to Purple Rain, no artist in pop history is more closely linked with purple than Prince."
    },
    "ROYALTY": {
        "ipa": "ˈrɔɪ.əl.ti",
        "pos": "noun",
        "definition": "Monarchs and imperial rulers, historically associated for millennia with rare, expensive Tyrian 'royal purple' dye.",
        "etymology": "From Old French roialte, from Vulgar Latin *rēgālitās, from Latin rēgālis ('kingly, royal').",
        "sentence": "Because ancient Phoenician murex-shell purple dye cost more than gold, wearing purple was reserved strictly for royalty."
    },
    # 2026-11-26 (Puzzle #1264)
    "BLUSH": {
        "ipa": "blʌʃ",
        "pos": "noun",
        "definition": "A soft, delicate pale pink hue reminiscent of a rosy flush on the cheeks.",
        "etymology": "From Old English blyscan ('to redden, glow'), related to Middle Low German bloschen.",
        "sentence": "The wedding florist paired ivory roses with soft blush ribbons across the reception tables."
    },
    "BUBBLEGUM": {
        "ipa": "ˈbʌb.əl.ɡʌm",
        "pos": "noun",
        "definition": "A bright, playful medium-pink color named after classic pink chewing gum.",
        "etymology": "Compound of bubble + gum; popularized after Walter Diemer dyed the first successful recipe pink in 1928.",
        "sentence": "She painted the vintage bicycle frame a cheerful bubblegum pink for the summer parade."
    },
    "CARNATION": {
        "ipa": "kɑːrˈneɪ.ʃən",
        "pos": "noun",
        "definition": "A warm, medium-rosy shade of pink inspired by the ruffled petals of the Dianthus caryophyllus flower.",
        "etymology": "From Middle French carnation ('flesh color'), from Latin carō, carnis ('flesh').",
        "sentence": "The Crayola box included a bright carnation pink crayon right beside salmon and magenta."
    },
    "CORAL": {
        "ipa": "ˈkɔːr.əl",
        "pos": "noun",
        "definition": "A vibrant pinkish-orange shade modeled after the hues of reef-building marine corals.",
        "etymology": "From Old French coral, from Latin corallium, from Ancient Greek κοράλλιον (korállion).",
        "sentence": "At sunset, the clouds above the coastline glowed in rich streaks of coral and gold."
    },
    "COMPACT": {
        "ipa": "ˈkɑːm.pækt",
        "pos": "noun",
        "definition": "A small, fuel-efficient passenger car class larger than a subcompact but smaller than a mid-size sedan.",
        "etymology": "From Latin compāctus ('joined together, closely packed'), past participle of compingere.",
        "sentence": "Navigating narrow downtown parking garages is far easier in a nimble compact car."
    },
    "CONVERTIBLE": {
        "ipa": "kənˈvɝː.t̬ə.bəl",
        "pos": "noun",
        "definition": "A passenger automobile fitted with a retractable soft or hard roof that folds down for open-air driving.",
        "etymology": "From Late Latin convertibilis ('capable of being turned or changed'), from convertere.",
        "sentence": "They lowered the top of the red convertible to enjoy the coastal breeze along Highway 1."
    },
    "HYBRID": {
        "ipa": "ˈhaɪ.brɪd",
        "pos": "noun",
        "definition": "A vehicle powered by a combination of an internal combustion engine and an electric motor.",
        "etymology": "From Latin hybrida ('offspring of two different breeds or origins'); applied to dual-powertrain cars in the late 20th century.",
        "sentence": "Switching to a plug-in hybrid cut the family's monthly gasoline expenses in half."
    },
    "MANUAL": {
        "ipa": "ˈmæn.ju.əl",
        "pos": "noun",
        "definition": "A stick-shift automobile equipped with a driver-operated clutch pedal and gearshift transmission.",
        "etymology": "From Old French manuel, from Latin manuālis ('of or belonging to the hand'), from manus ('hand').",
        "sentence": "Learning to drive a manual smoothly on steep San Francisco hills takes patience and clutch control."
    },
    "BEER": {
        "ipa": "bɪr",
        "pos": "noun",
        "definition": "A fermented malt beverage flavored with hops; famously Homer Simpson's beloved Duff Beer.",
        "etymology": "From Old English bēor, of West Germanic origin, related to Dutch bier and German Bier.",
        "sentence": "After a long shift at the nuclear plant, Homer unwinds with a frosty mug of Duff beer at Moe's."
    },
    "BOWLING": {
        "ipa": "ˈboʊ.lɪŋ",
        "pos": "noun",
        "definition": "An indoor lane sport in which players roll a heavy ball to knock down ten wooden pins; a favorite pastime of Homer Simpson.",
        "etymology": "From bowl (Middle English boule, from Old French boule, 'ball', from Latin bulla).",
        "sentence": "Homer proudly wore his Pin Pals league shirt every Tuesday night for bowling."
    },
    "DONUTS": {
        "ipa": "ˈdoʊ.nʌts",
        "pos": "noun",
        "definition": "Ring-shaped deep-fried pastries often glazed or frosted; Homer Simpson's signature obsession.",
        "etymology": "Shortened American spelling of doughnut (dough + nut, originally referring to small fried balls of dough).",
        "sentence": "A box of pink-frosted sprinkled donuts never lasts five minutes in the breakroom."
    },
    "TELEVISION": {
        "ipa": "ˈtɛl.ə.vɪʒ.ən",
        "pos": "noun",
        "definition": "A broadcast receiver for moving images and sound; the centerpiece of the Simpson family's iconic couch gag.",
        "etymology": "Hybrid coinage from Ancient Greek τῆλε (têle, 'far') + Latin vīsiō ('sight'), first coined in 1900.",
        "sentence": "Nothing beats sinking into the living room sofa to watch prime-time television after dinner."
    },
    "BOTTLE OF CHAMPAGNE": {
        "ipa": "ˈbɑː.t̬əl əv ʃæmˈpeɪn",
        "pos": "noun phrase",
        "definition": "A pressurized bottle of sparkling French wine whose cork is famously 'popped' during celebrations.",
        "etymology": "Named after the Champagne region of northeastern France, from Old French champagne ('open country', Latin campānia).",
        "sentence": "At the stroke of midnight, the hosts popped a chilled bottle of champagne to toast the new year."
    },
    "POPCORN": {
        "ipa": "ˈpɑːp.kɔːrn",
        "pos": "noun",
        "definition": "A variety of corn whose kernels expand and 'pop' into light white puffs when heated.",
        "etymology": "American English compound of pop (imitative of the bursting sound) + corn, recorded by the 1840s.",
        "sentence": "The buttery aroma of freshly popped popcorn filled the lobby of the neighborhood movie theater."
    },
    "THE QUESTION": {
        "ipa": "ðə ˈkwɛs.tʃən",
        "pos": "noun phrase",
        "definition": "Idiomatic shorthand for a marriage proposal, famously referenced in the phrase 'pop the question.'",
        "etymology": "From Old French question, from Latin quaestiō ('seeking, inquiry'); 'pop the question' dates to the early 18th century.",
        "sentence": "He planned a sunset picnic overlooking the bay before finally kneeling down to pop the question."
    },
    "WHEELIE": {
        "ipa": "ˈwiː.li",
        "pos": "noun",
        "definition": "An acrobatic maneuver in which a bicycle or motorcycle lifts its front wheel off the ground—commonly 'popped.'",
        "etymology": "Colloquial derivative of wheel + diminutive suffix -ie, popularized in 1960s drag-racing and BMX slang.",
        "sentence": "The BMX rider leaned back, pulled up on the handlebars, and popped a clean wheelie down the block."
    },
    # 2026-11-25 (Puzzle #1263)
    "LANE": {
        "ipa": "leɪn",
        "pos": "noun",
        "definition": "A designated longitudinal strip of a multi-lane highway or freeway marked for a single line of moving vehicles.",
        "etymology": "From Old English lanu ('narrow way, road between hedges or walls'), of Germanic origin.",
        "sentence": "The commuter signaled carefully before merging into the left passing lane on the interstate."
    },
    "MEDIAN": {
        "ipa": "ˈmiː.di.ən",
        "pos": "noun",
        "definition": "The central paved, landscaped, or barrier-lined strip separating opposing directions of traffic on a divided freeway.",
        "etymology": "From Latin mediānus ('middle, central'), from medius ('middle'); adopted in American highway engineering in the 1930s.",
        "sentence": "Crews installed a concrete jersey barrier along the freeway median to prevent head-on collisions."
    },
    "RAMP": {
        "ipa": "ræmp",
        "pos": "noun",
        "definition": "An inclined roadway segment connecting a surface street or interchange to a controlled-access freeway for entering or exiting.",
        "etymology": "From Old French rampe ('slope, ascent'), derived from ramper ('to climb or crawl').",
        "sentence": "Heavy morning congestion backed up traffic all the way down the highway exit ramp."
    },
    "SHOULDER": {
        "ipa": "ˈʃoʊl.dɚ",
        "pos": "noun",
        "definition": "The paved or graveled emergency strip bordering the outer edge of a highway or freeway.",
        "etymology": "From Old English sculdor ('human shoulder'); applied figuratively to the supportive outer edge of a road since the 19th century.",
        "sentence": "When the tire blew out, she steered safely onto the right shoulder and turned on her hazard lights."
    },
    "HALF-PIPE": {
        "ipa": "ˈhæf.paɪp",
        "pos": "noun",
        "definition": "A U-shaped ramp structure used in skateboarding, snowboarding, and BMX freestyle for launching aerial tricks.",
        "etymology": "Compound of half + pipe, coined in 1970s California skate culture to describe ramps resembling a giant pipe sliced lengthwise.",
        "sentence": "The Olympic snowboarder gained tremendous altitude launching off the icy rim of the super half-pipe."
    },
    "HORSESHOE": {
        "ipa": "ˈhɔːrs.ʃuː",
        "pos": "noun",
        "definition": "A U-shaped metal plate nailed or glued to the underside of a horse's hoof for protection, also used in lawn pitching games.",
        "etymology": "From Middle English hors-sho, compound of Old English hors + scōh ('shoe').",
        "sentence": "He pitched the iron horseshoe in a high arc, ringing the steel stake for three points."
    },
    "NECK PILLOW": {
        "ipa": "nɛk ˈpɪl.oʊ",
        "pos": "noun",
        "definition": "A contoured, U-shaped travel cushion designed to wrap around the neck and support the head while seated.",
        "etymology": "Compound of neck (Old English hnecca) + pillow (Old English pyle, from Latin pulvīnus).",
        "sentence": "Before boarding the overnight transatlantic flight, she clipped a memory-foam neck pillow to her carry-on bag."
    },
    "PARABOLA": {
        "ipa": "pəˈræb.ə.lə",
        "pos": "noun",
        "definition": "A symmetrical, open U-shaped plane curve formed by the intersection of a cone with a plane parallel to its side.",
        "etymology": "From Ancient Greek παραβολή (parabolḗ, 'comparison, juxtaposition'), coined by the mathematician Apollonius of Perga.",
        "sentence": "The arc of a basketball sailing toward the hoop traces a smooth mathematical parabola."
    },
    "DIMENSIONS": {
        "ipa": "dɪˈmɛn.ʃənz",
        "pos": "noun",
        "definition": "The measured length and width specifications of an object such as an area rug (e.g., 8' x 10').",
        "etymology": "From Latin dīmēnsiō ('a measuring'), from dīmētīrī ('to measure out').",
        "sentence": "Before ordering the woven runner online, double-check the exact hallway dimensions."
    },
    "MATERIAL": {
        "ipa": "məˈtɪr.i.əl",
        "pos": "noun",
        "definition": "The fiber or substance—such as wool, jute, silk, or polypropylene—from which a rug or textile is constructed.",
        "etymology": "From Late Latin māteriālis ('of or belonging to matter'), from māteria ('timber, substance').",
        "sentence": "Natural wool remains the most durable and stain-resistant material for high-traffic living room rugs."
    },
    "PILE": {
        "ipa": "paɪl",
        "pos": "noun",
        "definition": "The raised surface of cut or looped yarn fibers on a carpet or rug, determining its plushness and thickness.",
        "etymology": "From Latin pilus ('hair'), entering English via Anglo-Norman to describe the nap or upright fibers of velvet and carpeting.",
        "sentence": "A low-pile flat rug is much easier to vacuum beneath a dining room table than a deep shag."
    },
    "WEAVE": {
        "ipa": "wiːv",
        "pos": "noun",
        "definition": "The interlacing pattern or construction method—such as hand-knotted, braided, or flatweave—used to make a rug.",
        "etymology": "From Old English wefan ('to weave, interlace'), from Proto-Indo-European *webh-.",
        "sentence": "The artisan's tight herringbone weave gave the kilim rug remarkable strength and geometric texture."
    },
    "OBERMAN": {
        "ipa": "ˈoʊ.bɚ.mən",
        "pos": "proper noun",
        "definition": "A surname; in today's puzzle wordplay, the dog breed 'DOBERMAN' (Pinscher) minus its opening letter 'D'.",
        "etymology": "From German surname Dobermann (Karl Friedrich Louis Dobermann, the 19th-century German tax collector who bred the dog).",
        "sentence": "Dropping the initial D from Doberman leaves 'oberman', completing today's truncated dog-breed theme."
    },
    "OLLIE": {
        "ipa": "ˈɑː.li",
        "pos": "noun",
        "definition": "A foundational skateboarding jump; in today's puzzle wordplay, the herding dog breed 'COLLIE' minus its opening letter 'C'.",
        "etymology": "Skateboard trick named after Alan 'Ollie' Gelfand in 1978; 'collie' derives from Scottish dialect colley ('coal-black').",
        "sentence": "Although 'ollie' tempts a skateboarding decoy with half-pipe and ramp, adding a C reveals the classic collie."
    },
    "OODLE": {
        "ipa": "ˈuː.dəl",
        "pos": "noun",
        "definition": "A very great quantity (typically plural 'oodles'); in today's puzzle wordplay, the dog breed 'POODLE' minus its opening letter 'P'.",
        "etymology": "Informal 19th-century American English 'oodles'; 'poodle' derives from German Pudelhund ('puddle-dog', referring to water retrieval).",
        "sentence": "Restoring the missing P turns 'oodle' right back into a curly-coated poodle."
    },
    # 2026-11-24 (Puzzle #1262)
    "BOTTOM OUT": {
        "ipa": "ˌbɑː.t̬əm ˈaʊt",
        "pos": "verb phrase",
        "definition": "To reach the lowest point or level before stabilizing or beginning to rebound.",
        "etymology": "From bottom ('lowest surface') + out; originally financial jargon in the mid-20th century referring to price cycles.",
        "sentence": "Market analysts predicted that housing prices would bottom out by late autumn before recovering."
    },
    "CRATER": {
        "ipa": "ˈkreɪ.t̬ɚ",
        "pos": "verb",
        "definition": "To fall sharply, collapse suddenly, or suffer severe failure or loss.",
        "etymology": "Figurative verbal use of the noun crater (from Ancient Greek κρατήρ, kratēr, 'mixing bowl'), popularized in financial and political slang in the late 20th century.",
        "sentence": "Shares of the electric automaker cratered after third-quarter delivery numbers fell short of Wall Street estimates."
    },
    "NOSEDIVE": {
        "ipa": "ˈnoʊz.daɪv",
        "pos": "verb",
        "definition": "To plunge steeply downward or deteriorate rapidly.",
        "etymology": "Originating in early 20th-century aviation to describe an airplane plunging nose-first toward the ground.",
        "sentence": "Consumer confidence took a sharp nosedive following the unexpected hike in interest rates."
    },
    "TANK": {
        "ipa": "tæŋk",
        "pos": "verb",
        "definition": "To decline rapidly in value, fail miserably, or suffer a decisive loss.",
        "etymology": "Colloquial American slang, derived either from boxers 'taking a dive' into a water tank or pool, or from falling like a sunken storage cistern.",
        "sentence": "The summer blockbuster tanked at the international box office during its opening weekend."
    },
    "ACCORDION": {
        "ipa": "əˈkɔːr.di.ən",
        "pos": "noun",
        "definition": "A portable box-shaped musical instrument with folding bellows, metal reeds, and keys or buttons.",
        "etymology": "From German Akkordion, coined in Vienna in 1829 by Cyrill Demian, from Akkord ('musical chord, agreement') + suffix -ion.",
        "sentence": "The street musician played lively folk melodies on his vintage chromatic accordion."
    },
    "CUPCAKE LINER": {
        "ipa": "ˈkʌp.keɪk ˈlaɪ.nɚ",
        "pos": "noun",
        "definition": "A corrugated, pleated paper or foil cup used to line muffin tins during baking.",
        "etymology": "Compound of cupcake (first recorded in 1828) + liner (from Old French lignier, from Latin linum, 'flax/linen').",
        "sentence": "She peeled the pleated paper cupcake liner away carefully from the freshly baked chocolate muffin."
    },
    "FIREPLACE BELLOWS": {
        "ipa": "ˈfaɪr.pleɪs ˈbɛl.oʊz",
        "pos": "noun",
        "definition": "A mechanical device with expandable pleated sides that pumps a concentrated blast of air to stoke embers in a hearth.",
        "etymology": "From Old English bęlg / bylig ('bag, skin pouch'), related to bellan ('to roar'); pluralized for the two-handled device.",
        "sentence": "He squeezed the wooden handles of the fireplace bellows to blow fresh oxygen into the dying embers."
    },
    "PAPER FAN": {
        "ipa": "ˈpeɪ.pɚ fæn",
        "pos": "noun",
        "definition": "A handheld folding fan constructed with concertina-pleated paper and wooden or bamboo ribs.",
        "etymology": "Paper from Anglo-Norman papir (from papyrus) + fan from Old English fann (from Latin vannus, a winnowing fan).",
        "sentence": "In the summer heat, spectators cooled themselves by rapidly waving a pleated paper fan."
    },
    "MICROSCOPE": {
        "ipa": "ˈmaɪ.krə.skoʊp",
        "pos": "noun",
        "definition": "An optical or electronic instrument used for viewing magnified images of minute objects mounted on glass slides.",
        "etymology": "From Ancient Greek μικρός (mikrós, 'small') + σκοπέω (skopéō, 'look at, examine'); coined in the early 17th century.",
        "sentence": "The biology student carefully positioned the glass slide onto the stage of the compound microscope."
    },
    "PLAYGROUND": {
        "ipa": "ˈpleɪ.ɡraʊnd",
        "pos": "noun",
        "definition": "An outdoor recreation area equipped with children's play equipment such as swings, seesaws, and slides.",
        "etymology": "Compound of play (Old English plega) + ground (Old English grund, 'bottom, earth, territory').",
        "sentence": "Children lined up excitedly at the playground to take turns zooming down the tall spiral slide."
    },
    "POWERPOINT DECK": {
        "ipa": "ˈpaʊ.ɚ.pɔɪnt dɛk",
        "pos": "noun",
        "definition": "A collection or presentation sequence of electronic slides created with slide-presentation software.",
        "etymology": "Proprietary software brand PowerPoint (coined by Forethought, Inc. in 1987) + deck (borrowed from nautical ship decks and card decks).",
        "sentence": "The venture capitalist reviewed the 10-page PowerPoint deck before the startup founder began pitching."
    },
    "TROMBONE": {
        "ipa": "trɑːmˈboʊn",
        "pos": "noun",
        "definition": "A large brass wind instrument with a telescoping slide mechanism used to alter the acoustic tube length and pitch.",
        "etymology": "From Italian trombone, an augmentative derivative of tromba ('trumpet'), meaning literally 'large trumpet.'",
        "sentence": "The jazz soloist executed a smooth glissando by extending the telescoping slide of his brass trombone."
    },
    "AMINO ACID": {
        "ipa": "əˈmiː.noʊ ˈæs.ɪd",
        "pos": "noun",
        "definition": "A fundamental organic compound containing amino and carboxyl groups, linking in long polypeptide chains to construct proteins.",
        "etymology": "From amine (derivative of ammonia) + acid (from Latin acidus, 'sour'); synthesized in 19th-century biochemical nomenclature.",
        "sentence": "Ribosomes assemble individual amino acids into a polypeptide chain according to the messenger RNA sequence."
    },
    "BIG BOX STORE": {
        "ipa": "bɪɡ bɑːks stɔːr",
        "pos": "noun",
        "definition": "A physically large, warehouse-style retail chain establishment occupying a sprawling footprint.",
        "etymology": "Coined in American retail parlance in the late 20th century describing the cavernous, cube-like architectural footprint of mass merchandising chains.",
        "sentence": "On Saturday mornings, suburban shoppers flock to the local big box store to purchase bulk household goods."
    },
    "LINK": {
        "ipa": "lɪŋk",
        "pos": "noun",
        "definition": "A single loop, ring, or unit of a flexible chain or connected sequence.",
        "etymology": "From Middle English linke, from Old Norse hlekkr ('ring of a chain'), of Proto-Germanic origin.",
        "sentence": "The blacksmith examined every welded iron link to guarantee the anchor chain could withstand the tide."
    },
    "MOUNTAIN": {
        "ipa": "ˈmaʊn.tən",
        "pos": "noun",
        "definition": "A prominent natural elevation of the Earth's surface, frequently grouped with others into vast geographic chains or ranges.",
        "etymology": "From Anglo-Norman mountaine, from Vulgar Latin *montanea, from Latin mons ('mountain').",
        "sentence": "The Andes represent the longest continental mountain chain on Earth, spanning seven South American nations."
    },
    # 2026-11-23 (Puzzle #1261)
    "IOTA": {
        "ipa": "aɪˈoʊ.tə",
        "pos": "noun",
        "definition": "An extremely small amount; a minute quantity or microscopic jot.",
        "etymology": "From Ancient Greek ἰῶτα (iôta), the smallest letter of the Greek alphabet; borrowed into Latin and English to denote negligible quantities.",
        "sentence": "The defense attorney asserted that the prosecution had not presented an iota of corroborating proof."
    },
    "MODICUM": {
        "ipa": "ˈmɑː.dɪ.kəm",
        "pos": "noun",
        "definition": "A small quantity of a particular thing, especially something desirable such as dignity or restraint.",
        "etymology": "From Latin modicum, neuter singular of modicus ('moderate, restrained'), from modus ('measure').",
        "sentence": "Even during heated debates, the committee chair insisted on maintaining at least a modicum of civility."
    },
    "PARTICLE": {
        "ipa": "ˈpɑːr.tɪ.kəl",
        "pos": "noun",
        "definition": "A minute portion, fragment, or subatomic speck of matter.",
        "etymology": "From Old French particule, from Latin particula, diminutive of pars ('part, portion').",
        "sentence": "The laboratory technician calibrated the sensor to detect every tiny airborne particle in the cleanroom."
    },
    "SHRED": {
        "ipa": "ʃrɛd",
        "pos": "noun",
        "definition": "A tiny amount or minute remnant; used especially in negative expressions like 'not a shred of evidence.'",
        "etymology": "From Old English scrēad ('cutting, piece pared off, shred'), of Germanic origin.",
        "sentence": "Investigators searched the abandoned warehouse thoroughly, finding not a single shred of actionable evidence."
    },
    "DISTANCE": {
        "ipa": "ˈdɪs.təns",
        "pos": "noun",
        "definition": "The numerical amount of space between two geographic locations measured along a travel route.",
        "etymology": "From Old French distance, from Latin distantia ('standing apart, remoteness'), from distare.",
        "sentence": "The dashboard display updated the remaining distance as the road trip approached the mountain pass."
    },
    "ETA": {
        "ipa": "ˌiː.tiːˈeɪ",
        "pos": "noun",
        "definition": "Acronym for Estimated Time of Arrival, showing the projected clock time an itinerary will complete.",
        "etymology": "Mid-20th century military and civil aviation initialism for Estimated Time of Arrival.",
        "sentence": "The driver texted the family an updated ETA after recalculating the route around freeway maintenance."
    },
    "ROUTE": {
        "ipa": "ruːt",
        "pos": "noun",
        "definition": "A specific designated course or series of roads traveled between origin and destination.",
        "etymology": "From Old French route ('road, path, way'), from Latin rupta (via) ('broken highway/way').",
        "sentence": "The navigation software automatically mapped the most scenic coastal route to avoid gridlock."
    },
    "TRAFFIC": {
        "ipa": "ˈtræf.ɪk",
        "pos": "noun",
        "definition": "The flow and density of motor vehicles traveling along roadways and street intersections.",
        "etymology": "From Italian trafficare ('to carry on trade or transit'), origin uncertain; adapted to vehicular movement.",
        "sentence": "Early morning commuter traffic on the interstate moved smoothly without unexpected slowdowns."
    },
    "BLACK": {
        "ipa": "blæk",
        "pos": "adjective",
        "definition": "Designating 'black metal', an extreme heavy metal music subgenre marked by fast tempos and shrieked vocals.",
        "etymology": "From Old English blæc ('dark, black'); adopted in early 1980s music press following Venom's landmark album.",
        "sentence": "The underground recording festival celebrated legendary Scandinavian pioneers of early black metal."
    },
    "DOOM": {
        "ipa": "duːm",
        "pos": "noun",
        "definition": "Designating 'doom metal', an extreme metal subgenre characterized by molasses-slow tempos and crushing bass.",
        "etymology": "From Old English dōm ('judgment, decree, fate'); applied to ominous, heavy, down-tuned rock in the 1980s.",
        "sentence": "The band delivered a hypnotic doom metal performance powered by thunderous, low-frequency amplifiers."
    },
    "NU": {
        "ipa": "nuː",
        "pos": "adjective",
        "definition": "Designating 'nu-metal', a late-1990s heavy rock fusion subgenre incorporating hip-hop, funk, and alternative hooks.",
        "etymology": "Phonetic respelling of 'new', coined by music critics in the mid-1990s to classify alternative metal acts.",
        "sentence": "The stadium tour featured turn-of-the-millennium nu-metal anthems complete with turntables and downtuned guitars."
    },
    "THRASH": {
        "ipa": "θræʃ",
        "pos": "noun",
        "definition": "Designating 'thrash metal', an aggressive, fast-paced heavy metal subgenre famous for double-bass drumming.",
        "etymology": "Variant of Middle English threshen ('to strike repeatedly, beat'); used since the 1980s for blistering speed metal.",
        "sentence": "The energetic audience packed the arena floor during the veteran band's signature thrash metal set."
    },
    "CHICKPEA": {
        "ipa": "ˈtʃɪk.piː",
        "pos": "noun",
        "definition": "A round, nutrient-dense legume (garbanzo bean), starting with the juvenile bird word 'chick'.",
        "etymology": "From French chiche ('chickpea', from Latin cicer) combined with English pea; popular in Mediterranean dishes.",
        "sentence": "The chef blended cooked chickpeas with tahini and fresh lemon juice to prepare velvety hummus."
    },
    "CUBISM": {
        "ipa": "ˈkjuː.bɪ.zəm",
        "pos": "noun",
        "definition": "A 20th-century avant-garde art style depicting subjects from multiple viewpoints, starting with 'cub'.",
        "etymology": "From French cubisme, coined in 1908 by French art critics referencing geometric cubes in Braque's landscapes.",
        "sentence": "The museum retrospective highlighted the groundbreaking transition from realism into synthetic cubism."
    },
    "LAMBDA": {
        "ipa": "ˈlæm.də",
        "pos": "noun",
        "definition": "The eleventh letter of the Greek alphabet (Λ, λ), starting with the baby sheep word 'lamb'.",
        "etymology": "From Ancient Greek λάμβδα (lámbda), borrowed from Semitic origins (Phoenician lamedh, 'goad').",
        "sentence": "The physics professor wrote the Greek letter lambda on the chalkboard to indicate wave length."
    },
    "PUPIL": {
        "ipa": "ˈpjuː.pəl",
        "pos": "noun",
        "definition": "The dark aperture at the center of the eye's iris, starting with the juvenile dog word 'pup'.",
        "etymology": "From Old French pupille, from Latin pupilla ('little girl, doll, pupil of the eye', reflecting miniature reflections).",
        "sentence": "The ophthalmologist noted that each pupil dilated symmetrically in response to low ambient lighting."
    },
    # 2026-11-22 (Puzzle #1260)
    "HOST": {
        "ipa": "hoʊst",
        "pos": "noun",
        "definition": "A great number or vast multitude of people, elements, or things (e.g., 'a host of opportunities').",
        "etymology": "From Old French host, from Latin hostis ('army, multitude', originally 'stranger/enemy'); evolved in Middle English to denote a large company.",
        "sentence": "The museum exhibition attracted a host of visitors and art scholars from around the world."
    },
    "MASS": {
        "ipa": "mæs",
        "pos": "noun",
        "definition": "A large quantity, bulk, or aggregate multitude collected or gathered together.",
        "etymology": "From Old French masse, from Latin massa ('dough, lump, that which adheres like dough'), from Greek maza.",
        "sentence": "A dense mass of spectators gathered along the waterfront to watch the evening fireworks display."
    },
    "SEA": {
        "ipa": "siː",
        "pos": "noun",
        "definition": "A vast expanse, multitude, or overwhelming quantity of something resembling the ocean (e.g., 'a sea of faces').",
        "etymology": "From Old English sǣ; metaphorically applied to endless or vast quantities since the 14th century.",
        "sentence": "Looking out from the convention stage, the keynote speaker saw an inspiring sea of expectant faces."
    },
    "SLEW": {
        "ipa": "sluː",
        "pos": "noun",
        "definition": "A large number or multitude; a great quantity of items, issues, or options.",
        "etymology": "From Irish sluagh ('army, host, multitude'); entered North American colloquial English in the early 19th century.",
        "sentence": "The updated software release fixed a slew of legacy bugs and introduced notable performance boosts."
    },
    "GEE": {
        "ipa": "dʒiː",
        "pos": "interjection",
        "definition": "An exclamation expressing surprise, wonder, mild enthusiasm, or hesitation spoken before reacting.",
        "etymology": "19th-century American colloquial euphemism for 'Jesus'; frequently used in friendly conversational exclamations.",
        "sentence": "'Gee, I had no idea the botanical garden featured so many rare orchids,' exclaimed the tourist."
    },
    "SAY": {
        "ipa": "seɪ",
        "pos": "interjection",
        "definition": "An exclamation used to attract attention, introduce a thought, or express surprise before reacting.",
        "etymology": "Imperative form of Old English secgan ('to speak, utter'); used as a conversational interjection since the 16th century.",
        "sentence": "'Say, did you happen to see the latest crossword puzzle challenge in the Sunday edition?'"
    },
    "WELL": {
        "ipa": "wɛl",
        "pos": "interjection",
        "definition": "An exclamation used to express surprise, contemplation, concession, or hesitation before delivering a reaction.",
        "etymology": "From Old English wel ('in a satisfactory manner'); developed into an introductory discourse particle in Middle English.",
        "sentence": "'Well, that certainly turned out far better than anyone in the room anticipated!'"
    },
    "WHY": {
        "ipa": "waɪ",
        "pos": "interjection",
        "definition": "An exclamation expressing mild surprise, indignation, protest, or discovery before reacting.",
        "etymology": "From Old English hwȳ (instrumental case of hwæt 'what'); adopted as an exclamatory discourse marker in early modern English.",
        "sentence": "'Why, bless my soul, I haven't seen a monarch butterfly in this meadow in over ten years!'"
    },
    "BATH": {
        "ipa": "bæθ",
        "pos": "noun phrase element",
        "definition": "A soaking in water scented with soap lather; completes the compound 'bubble bath'.",
        "etymology": "From Old English bæþ; 'bubble bath' was popularized in 20th-century consumer toiletries to describe fragrant, foaming soaks.",
        "sentence": "After a long and grueling marathon run, soaking in a warm bubble bath offered instant relief."
    },
    "GUM": {
        "ipa": "ɡʌm",
        "pos": "noun phrase element",
        "definition": "A sweet, chewy confection designed to be blown into inflatable spheres; completes 'bubble gum'.",
        "etymology": "From Old French gomme, from Late Latin gummi; Walter Diemer invented the iconic pink 'bubble gum' formula at Fleer in 1928.",
        "sentence": "The vintage candy shop counter displayed colorful rolls of pink bubble gum and retro novelty sweets."
    },
    "TEA": {
        "ipa": "tiː",
        "pos": "noun phrase element",
        "definition": "A Taiwanese beverage featuring iced tea blended with milk and chewy tapioca pearls; completes 'bubble tea'.",
        "etymology": "Originating in Taichung and Tainan, Taiwan during the 1980s; 'bubble tea' (boba) quickly gained worldwide popularity.",
        "sentence": "The students stopped by the local cafe after class to order iced jasmine milk bubble tea with brown sugar boba."
    },
    "WRAP": {
        "ipa": "ræp",
        "pos": "noun phrase element",
        "definition": "Flexible transparent plastic sheeting with regularly spaced air-filled hemispheres; completes 'bubble wrap'.",
        "etymology": "Invented in 1957 by engineers Alfred Fielding and Marc Chavannes; trademarked by Sealed Air Corporation as Bubble Wrap.",
        "sentence": "Carefully enclosing the antique porcelain vase in sheets of bubble wrap prevented transit damage."
    },
    "EWE": {
        "ipa": "juː",
        "pos": "noun",
        "definition": "An adult female sheep; homophone of the second-person personal pronoun 'you'.",
        "etymology": "From Old English ēowu ('female sheep'), from Proto-Germanic awiz; phonetically identical to modern English 'you'.",
        "sentence": "The gentle ewe grazed peacefully in the highland pasture, keeping a protective watch over her twin lambs."
    },
    "HEE": {
        "ipa": "hiː",
        "pos": "interjection / noun",
        "definition": "A syllable used to represent giggling, tittering, or laughter (as in 'hee-hee'); homophone of the third-person pronoun 'he'.",
        "etymology": "Onomatopoeic representation of light, high-pitched laughter; recorded in English literature since the Middle English era.",
        "sentence": "A mischievous hee-hee of giggles rippled through the front row when the puppeteer made a silly face."
    },
    "WEE": {
        "ipa": "wiː",
        "pos": "adjective",
        "definition": "Very small, tiny, or diminutive; homophone of the first-person plural personal pronoun 'we'.",
        "etymology": "From Middle English wei ('a small quantity'), reinforced by Scottish dialect; phonetically identical to the pronoun 'we'.",
        "sentence": "Just past the stone archway stood a wee cottage nestled warmly at the foot of the misty glen."
    },
    # 2026-11-21 (Puzzle #1259)
    "BLACK AND WHITE": {
        "ipa": "blæk ənd waɪt",
        "pos": "noun phrase",
        "definition": "A round deli or bakery cookie frosted with half vanilla fondant and half chocolate fudge; iconic New York confection.",
        "etymology": "A staple of early 20th-century New York German-Jewish bakeries (originally Amerikaner), celebrating distinct dual frostings.",
        "sentence": "We picked up a fresh black and white cookie from the Manhattan bakery counter for dessert."
    },
    "BUTTER": {
        "ipa": "ˈbʌtər",
        "pos": "noun / adjective",
        "definition": "A rich, melt-in-the-mouth cookie made with a high proportion of butter, flour, and sugar, such as shortbread or Danish butter cookies.",
        "etymology": "From Old English butere, from Latin butyrum; traditional European butter cookies date back to medieval baking tins.",
        "sentence": "Danish butter cookies packaged in the classic blue royal tin are a beloved holiday tradition."
    },
    "GIRL SCOUT": {
        "ipa": "ɡɜːrl skaʊt",
        "pos": "noun phrase",
        "definition": "A variety of cookies sold annually by the youth organization to fund troop activities, including Thin Mints and Samoas.",
        "etymology": "Founded in 1912 by Juliette Gordon Low; their nationwide annual cookie sales program began in 1917 to fund community projects.",
        "sentence": "Every February, local troops set up cookie booths offering beloved Girl Scout cookie varieties."
    },
    "SUGAR": {
        "ipa": "ˈʃʊɡər",
        "pos": "noun / adjective",
        "definition": "A tender, classic drop or rolled cookie made with sugar, flour, butter, eggs, and vanilla, often cut into decorative holiday shapes.",
        "etymology": "From Old French sucre, from Arabic sukkar; simple sugar cookie recipes evolved in 18th-century Pennsylvania Dutch communities.",
        "sentence": "The children decorated crisp sugar cookies with colorful royal icing and festive sprinkles."
    },
    "COURTESY": {
        "ipa": "ˈkɜːrtəsi",
        "pos": "noun",
        "definition": "Polite, respectful, and considerate behavior exhibited by staff members, frequently measured on customer experience surveys.",
        "etymology": "From Old French courtoisie ('courtly manners, politeness'), originating in medieval European royal courts.",
        "sentence": "Front-desk agents received top marks for their professionalism, warmth, and courtesy on the guest survey."
    },
    "HELPFULNESS": {
        "ipa": "ˈhɛlpfəlnəs",
        "pos": "noun",
        "definition": "The quality of providing useful assistance, guidance, and effective problem resolution to a client or patron.",
        "etymology": "From Old English helpan ('to assist') + -ful + -ness, describing proactive willingness to support others.",
        "sentence": "Customer satisfaction soared thanks to the promptness and genuine helpfulness of the support desk."
    },
    "SATISFACTION": {
        "ipa": "ˌsætɪsˈfækʃən",
        "pos": "noun",
        "definition": "The overall fulfillment of a customer's expectations, needs, or desires; a primary benchmark metric in service feedback.",
        "etymology": "From Old French satisfaction, from Latin satisfactio ('a making enough'), from satis ('enough') + facere ('to make')." ,
        "sentence": "The annual customer satisfaction index revealed high consumer confidence in the new platform update."
    },
    "WAIT TIME": {
        "ipa": "weɪt taɪm",
        "pos": "noun phrase",
        "definition": "The duration of time a customer must spend in queue before being served or receiving support; a key efficiency KPI.",
        "etymology": "Compound of wait (from Anglo-Norman waitier, 'to watch, guard') and time (Old English tīma); fundamental operational metric.",
        "sentence": "Implementing automated triage helped slash the average support call wait time by over sixty percent."
    },
    "EMPRESS": {
        "ipa": "ˈɛmprɪs",
        "pos": "proper noun / noun",
        "definition": "Major Arcana card III in the tarot deck, embodying fertility, maternal abundance, nature, creation, and nurturing harmony.",
        "etymology": "From Old French emperesse, feminine of emperor (from Latin imperator); represents creative sovereignty in divination.",
        "sentence": "Draped in starry robes amidst golden wheat fields, the Empress card signifies fruitful beginnings and creative growth."
    },
    "FOOL": {
        "ipa": "fuːl",
        "pos": "proper noun / noun",
        "definition": "Major Arcana card 0 in the tarot deck, depicting a traveler stepping into the unknown, representing spontaneity, innocence, and new journeys.",
        "etymology": "From Old French fol ('madman, jester'), from Latin follis ('bellows, windbag'); numbered zero as the eternal wanderer.",
        "sentence": "Standing fearlessly on the precipice of a high cliff, the Fool card symbolizes taking a leap of faith into new adventures."
    },
    "HIEROPHANT": {
        "ipa": "ˈhaɪərəˌfænt",
        "pos": "proper noun / noun",
        "definition": "Major Arcana card V in the tarot deck (also known as the Pope), symbolizing spiritual wisdom, tradition, institutions, and sacred doctrine.",
        "etymology": "From ancient Greek hierophantēs ('one who reveals holy mysteries'), from hieros ('sacred') + phainein ('to show').",
        "sentence": "Seated between grand temple pillars, the Hierophant card represents formal mentorship, tradition, and esoteric guidance."
    },
    "BREATH": {
        "ipa": "brɛθ",
        "pos": "noun",
        "definition": "The air inhaled and exhaled in respiration; completes the idiom 'hold your breath' meaning to wait anxiously or expectantly.",
        "etymology": "From Old English brǣþ ('odor, scent, vapor'); the idiom 'don't hold your breath' arose in 19th-century colloquial English.",
        "sentence": "Fans were advised not to hold their breath waiting for the reclusive studio to announce an immediate sequel."
    },
    "HORSES": {
        "ipa": "ˈhɔːrsɪz",
        "pos": "noun (plural)",
        "definition": "Large domesticated equines; completes the popular idiom 'hold your horses' meaning to wait, slow down, or exercise patience.",
        "etymology": "From Old English hors; 19th-century American vernacular referencing physically reining in equine carriage teams before rushing.",
        "sentence": "The manager told eager investors to hold their horses until the audited quarterly earnings were finalized."
    },
    "OWN": {
        "ipa": "oʊn",
        "pos": "pronoun / noun",
        "definition": "One's personal belonging or standing; completes the idiom 'hold your own' meaning to maintain one's position against competition or challenge.",
        "etymology": "From Old English āgen ('possessed, personal'); the phrase 'to hold one's own' has been recorded since the 14th century.",
        "sentence": "Despite competing against well-funded enterprise giants, the lean startup was able to hold its own in market share."
    },
    "TONGUE": {
        "ipa": "tʌŋ",
        "pos": "noun",
        "definition": "The fleshy muscular organ of speech; completes the idiom 'hold your tongue' meaning to refrain from speaking or remain silent.",
        "etymology": "From Old English tunge; the idiom 'hold thy tongue' appears throughout Middle English and Shakespearean drama.",
        "sentence": "He wisely decided to hold his tongue during the heated debate rather than inflaming the disagreement further."
    },
    # 2026-11-20 (Puzzle #1258)
    "ACE": {
        "ipa": "eɪs",
        "pos": "noun / adjective",
        "definition": "A person who excels at a particular sport, craft, or other activity; an expert or standout performer.",
        "etymology": "From Old French as, from Latin as ('a unit, copper coin, unit of weight'), originally the one-dot face of a die or card.",
        "sentence": "She proved to be an absolute ace at troubleshooting complex network architectures under tight deadlines."
    },
    "BEAST": {
        "ipa": "biːst",
        "pos": "noun / slang",
        "definition": "A person who is exceptionally talented, tenacious, or dominant in their field or physical discipline.",
        "etymology": "From Old French beste, from Latin bestia ('animal, wild creature'); modern colloquial usage praises relentless capability.",
        "sentence": "The lead developer worked like an absolute beast to deliver the entire zero-cost automation suite overnight."
    },
    "MAVEN": {
        "ipa": "ˈmeɪvən",
        "pos": "noun",
        "definition": "A trusted expert or connoisseur in a particular subject, field, or craft who seeks to share knowledge.",
        "etymology": "From Yiddish meyvn, ultimately from Hebrew mevin ('one who understands, discerning person').",
        "sentence": "As an editorial maven, she spotted subtle typographical inconsistencies that everyone else had overlooked."
    },
    "WIZARD": {
        "ipa": "ˈwɪzəd",
        "pos": "noun",
        "definition": "A person who is extraordinarily clever or skilled at something; a maestro of a craft.",
        "etymology": "From Middle English wisard ('wise person, sage'), from wis ('wise') and the suffix -ard.",
        "sentence": "Our database wizard optimized the query pipeline to execute in mere milliseconds."
    },
    "CATCH": {
        "ipa": "kætʃ",
        "pos": "verb",
        "definition": "To observe, notice, or detect something briefly or unexpectedly; to perceive with the senses.",
        "etymology": "From Anglo-Norman cachier ('to catch, hunt'), from Late Latin captiare ('to try to seize').",
        "sentence": "Did you catch that subtle flicker in the studio lighting during the opening take?"
    },
    "CLOCK": {
        "ipa": "klɒk",
        "pos": "verb / slang",
        "definition": "To notice, observe, or register someone or something; to detect an arrival or change.",
        "etymology": "From Middle Dutch klocke ('bell, clock'); mid-20th-century vernacular for observing keenly.",
        "sentence": "Security personnel were quick to clock the suspicious individual pacing near the restricted gate."
    },
    "REGISTER": {
        "ipa": "ˈrɛdʒɪstər",
        "pos": "verb",
        "definition": "To perceive, become aware of, or make a conscious impression in the mind; to notice.",
        "etymology": "From Medieval Latin registrare ('to record, note down'), from Late Latin regesta ('list, register').",
        "sentence": "The sudden drop in room temperature took a few moments to register with the focused engineers."
    },
    "SPOT": {
        "ipa": "spɒt",
        "pos": "verb",
        "definition": "To catch sight of, discern, or detect something that is often difficult to see or locate.",
        "etymology": "From Middle English spotte, related to Old Norse spotti ('small piece, speck'); developed into a verb for seeing distinct marks.",
        "sentence": "An experienced birdwatcher can spot a hidden owl camouflaged among dense pine branches."
    },
    "MINIATURE": {
        "ipa": "ˈmɪnɪtʃər",
        "pos": "adjective / noun",
        "definition": "Representing or being a much smaller version of a standard animal breed or object; e.g., Miniature Schnauzer.",
        "etymology": "From Italian miniatura ('manuscript illumination in red lead minium'); later generalized to anything crafted on a tiny scale.",
        "sentence": "The kennel club featured miniature varieties of traditional working breeds adapted for apartment living."
    },
    "POCKET": {
        "ipa": "ˈpɒkɪt",
        "pos": "adjective / noun",
        "definition": "Denoting a small, compact breed or size of animal; e.g., pocket beagle or pocket pet.",
        "etymology": "From Anglo-Norman pokete, diminutive of poke ('pouch, bag'); applied to breeds small enough to carry easily.",
        "sentence": "Pocket pets like hamsters and sugar gliders require specialized habitats and gentle handling."
    },
    "TEACUP": {
        "ipa": "ˈtiːkʌp",
        "pos": "adjective / noun",
        "definition": "Describing an exceptionally tiny variety of a toy dog breed bred to weigh four pounds or less.",
        "etymology": "Compound of tea + cup; 20th-century colloquial descriptor for puppies small enough to sit inside a porcelain teacup.",
        "sentence": "Her teacup Yorkie wore a tiny fleece coat while resting comfortably inside her handbag."
    },
    "TOY": {
        "ipa": "tɔɪ",
        "pos": "adjective / noun",
        "definition": "An official classification for the smallest recognized group of companion dog breeds; e.g., Toy Poodle.",
        "etymology": "From Middle English toye ('amusement, trifle, trinket'); formalized by kennel clubs in the 19th century.",
        "sentence": "Toy dog breeds were historically bred as affectionate lap companions for royal courts across Europe."
    },
    "CANDELABRA": {
        "ipa": "ˌkændəˈlɑːbrə",
        "pos": "noun",
        "definition": "A large branched candlestick or chandelier; wordplay term that ends with the lingerie item 'bra'.",
        "etymology": "From Latin candelabrum ('candlestick'), from candela ('candle'); lateral wordplay concludes with the undergarment bra.",
        "sentence": "A grand silver candelabra illuminated the banquet table, cleverly ending in the lingerie piece 'bra'."
    },
    "COWSLIP": {
        "ipa": "ˈkaʊslɪp",
        "pos": "noun",
        "definition": "A wild European primrose with fragrant yellow flowers; wordplay term that ends with the lingerie item 'slip'.",
        "etymology": "From Old English cūslæppe ('cow slime/droppings', referring to pastures where it grew); concludes with 'slip'.",
        "sentence": "Yellow cowslip bloomed across the English meadow, hiding the feminine undergarment 'slip' in its suffix."
    },
    "DIPHTHONG": {
        "ipa": "ˈdɪfθɒŋ",
        "pos": "noun",
        "definition": "A complex vowel sound that glides smoothly from one vowel to another in a single syllable; ends in 'thong'.",
        "etymology": "From ancient Greek diphthongos ('having two sounds'), from di- ('two') + phthongos ('sound'); lateral wordplay ends in 'thong'.",
        "sentence": "The vowel sound in 'coin' is a classic diphthong, which amusingly terminates with the lingerie term 'thong'."
    },
    "STUTTGARTER": {
        "ipa": "ˈʃtʊtɡɑːrtər",
        "pos": "noun / adjective",
        "definition": "A native of Stuttgart, Germany, or a variety of heirloom onion ('Stuttgarter Riesen'); ends in 'garter'.",
        "etymology": "From German Stuttgart (literally 'stud farm garden', from Old High German stuot + garten); ends in the lingerie item 'garter'.",
        "sentence": "Gardeners prize the heirloom Stuttgarter onion, whose name playfully concludes with a bridal 'garter'."
    },
    # 2026-11-19 (Puzzle #1257)
    "BORE": {
        "ipa": "bɔːr",
        "pos": "verb",
        "definition": "To make a hole in something with a tool, drill, or by burrowing deeply into the earth.",
        "etymology": "From Old English borian ('to bore, pierce through'), from Proto-Germanic *burōną ('to drill').",
        "sentence": "Engineers used heavy machinery to bore a wide ventilation shaft deep into the granite hillside."
    },
    "BURROW": {
        "ipa": "ˈbɜːroʊ",
        "pos": "verb / noun",
        "definition": "To make a hole or tunnel into or under something by excavating earth; also the dwelling hole of an animal.",
        "etymology": "From Middle English borow ('shelter, mound'), related to Old English burg ('fortified place') and Old High German burg.",
        "sentence": "The prairie dogs burrow complex multi-chambered tunnels beneath the dry grassland soil."
    },
    "DIG": {
        "ipa": "dɪɡ",
        "pos": "verb",
        "definition": "To break up and move earth with a tool or hands; to make a hole or cavity in the ground.",
        "etymology": "From Old French diguer ('to build a dike, dig'), ultimately from Germanic *dīkaz ('dike, ditch').",
        "sentence": "Gardeners dig small holes into the nutrient-rich topsoil before planting spring bulbs."
    },
    "TUNNEL": {
        "ipa": "ˈtʌnəl",
        "pos": "verb / noun",
        "definition": "To dig or excavate a subterranean passage through or under the ground or an obstruction.",
        "etymology": "From Old French tonel ('cask, barrel-like net'), derived from tonneau ('cask'), later applied to subterranean arched passages.",
        "sentence": "Mining crews tunnel steadily through the mountain to create a safe underground rail route."
    },
    "CORK": {
        "ipa": "kɔːrk",
        "pos": "noun",
        "definition": "The buoyant, water-resistant outer bark of the cork oak tree (Quercus suber), harvested for bottle stoppers and insulation.",
        "etymology": "From Spanish corcho, from Latin cortex ('bark, rind of a tree'), preserved in Mediterranean forestry.",
        "sentence": "Harvesting sustainable cork from the bark of living oak trees does not harm the mature trees."
    },
    "RESIN": {
        "ipa": "ˈrɛzɪn",
        "pos": "noun",
        "definition": "A sticky, viscous organic substance exuded by coniferous trees, which hardens upon air exposure and produces amber.",
        "etymology": "From Old French resine, from Latin resina, likely borrowed from ancient Greek rhetine ('pine resin').",
        "sentence": "Ancient pine resin fossilizes over millions of years to form translucent golden amber beads."
    },
    "SAP": {
        "ipa": "sæp",
        "pos": "noun",
        "definition": "The vital nutrient-carrying fluid that circulates through the vascular system of trees and woody plants.",
        "etymology": "From Old English sæp ('sap, plant juice'), from Proto-Germanic *sapą, cognate with Middle Dutch sap ('juice').",
        "sentence": "Sugar maple farmers collect clear sugary sap in early spring to boil into rich maple syrup."
    },
    "WOOD": {
        "ipa": "wʊd",
        "pos": "noun",
        "definition": "The hard, fibrous structural tissue found beneath the bark in the trunks and branches of trees.",
        "etymology": "From Old English widu or wudu ('tree, forest, wood timber'), from Proto-Germanic *widuz.",
        "sentence": "Dense hardwood timber harvested from mature maple trees provides resilient flooring for homes."
    },
    "CORD": {
        "ipa": "kɔːrd",
        "pos": "noun",
        "definition": "An insulated flexible electric cable connecting an electrical appliance to a power source or outlet.",
        "etymology": "From Old French corde, from Latin chorda ('string, cord'), from Ancient Greek khorde ('string, gut').",
        "sentence": "She coiled the power cord neatly around the base of the blender before storing it in the cabinet."
    },
    "HOUSING": {
        "ipa": "ˈhaʊzɪŋ",
        "pos": "noun",
        "definition": "The rigid protective outer casing or enclosure that protects the internal mechanical or electrical components of an appliance.",
        "etymology": "Derived from the verb house, from Old English hūsian ('to shelter, enclose in a structure').",
        "sentence": "The durable plastic housing shields the electric motor from moisture and kitchen spills."
    },
    "PLUG": {
        "ipa": "plʌɡ",
        "pos": "noun",
        "definition": "A device with metallic prongs inserted into an electrical socket to make an electrical connection for an appliance.",
        "etymology": "From Middle Dutch plugge ('wooden peg, bung'), later adapted to electrical pronged connectors in the 19th century.",
        "sentence": "Ensure the electrical plug is firmly seated in the grounded wall receptacle before turning on the kettle."
    },
    "SWITCH": {
        "ipa": "swɪtʃ",
        "pos": "noun",
        "definition": "A mechanical or electronic control device for making, breaking, or changing the connections in an electrical circuit.",
        "etymology": "From Middle Dutch switse ('flexible twig'), metaphorically applied to railroad points and mechanical lever contacts.",
        "sentence": "An illuminated toggle switch on the front panel indicates whether the espresso machine is heated."
    },
    "EINSTEIN": {
        "ipa": "ˈaɪnstaɪn",
        "pos": "proper noun",
        "definition": "Albert Einstein, theoretical physicist who formulated general relativity; word begins and ends with the exact letters 'EIN'.",
        "etymology": "From German Ein ('one') + Stein ('stone'); also an eponymous unit of photochemical energy and synonym for genius.",
        "sentence": "The name Einstein begins and ends with 'ein', making it a classic linguistic mirror in wordplay puzzles."
    },
    "GALANGAL": {
        "ipa": "ɡəˈlæŋɡəl",
        "pos": "noun",
        "definition": "An aromatic Southeast Asian rhizome related to ginger; word begins and ends with the exact letters 'GAL'.",
        "etymology": "From Arabic khulanjan, from Chinese gāoliángjiāng ('mild ginger from Gaoliang'), entering English via Old French galingale.",
        "sentence": "Chefs slice fresh galangal rhizomes into fragrant tom kha gai broth for a distinct citrusy-pine aroma."
    },
    "HOTSHOT": {
        "ipa": "ˈhɒtʃɒt",
        "pos": "noun",
        "definition": "A conspicuously skilled, ambitious, or flashy person; word begins and ends with the exact letters 'HOT'.",
        "etymology": "Compound of English hot + shot, first recorded in the 16th century describing reckless, hot-tempered individuals.",
        "sentence": "The tech startup hired an energetic hotshot developer to spearhead their machine learning architecture."
    },
    "UNDERGROUND": {
        "ipa": "ˌʌndərˈɡraʊnd",
        "pos": "adjective / noun / adverb",
        "definition": "Situated or occurring beneath the surface of the earth; word begins and ends with the exact letters 'UND'.",
        "etymology": "Compound of Old English under ('beneath') + grund ('ground, earth foundation').",
        "sentence": "The London Underground network operates thousands of electric trains through subterranean tube tunnels daily."
    },
    # 2026-11-18 (Puzzle #1256)
    "JUICY": {
        "ipa": "ˈdʒuːsi",
        "pos": "adjective",
        "definition": "Full of juice, succulent, and rich in liquid moisture; a classic descriptor for fresh ripe lemons.",
        "etymology": "From Middle English jousi, from Old French jus ('juice'), derived from Latin ius ('broth, sauce').",
        "sentence": "She sliced into the juicy lemon and squeezed the tart juice over grilled salmon."
    },
    "OVOID": {
        "ipa": "ˈoʊvɔɪd",
        "pos": "adjective / noun",
        "definition": "Egg-shaped or elliptical in three dimensions; the characteristic botanical shape of citrus fruits like lemons.",
        "etymology": "From French ovoïde, formed from Latin ovum ('egg') and Greek -oeides ('resembling, like').",
        "sentence": "Botanists categorize lemons as ovoid hesperidia due to their distinctively tapered, egg-like geometry."
    },
    "SOUR": {
        "ipa": "saʊər",
        "pos": "adjective",
        "definition": "Having an acid, tart, or tangy taste characteristic of lemons, vinegar, and citric acid.",
        "etymology": "From Old English sūr ('sour, acid'), a Proto-Germanic root preserved across Dutch zuur and German sauer.",
        "sentence": "The child made a funny face after tasting the delightfully sour lemon wedge."
    },
    "YELLOW": {
        "ipa": "ˈjɛloʊ",
        "pos": "adjective / noun",
        "definition": "Having the vivid primary color between green and orange in the spectrum; the signature color of ripe lemons.",
        "etymology": "From Old English geolu ('yellow'), from Proto-Germanic gelwaz, related to Latin galbus ('pale green, yellow').",
        "sentence": "Bright yellow lemons hung in clusters from the sunlit branches in the orchard."
    },
    "BUZZ": {
        "ipa": "bʌz",
        "pos": "noun / verb",
        "definition": "A rapid vibrating humming sound produced by bees beating their wings; also an energetic atmosphere.",
        "etymology": "An onomatopoeic word originating in late Middle English, imitating the rapid vibration of insect wings.",
        "sentence": "A gentle buzz filled the warm summer meadow as honeybees worked across lavender blooms."
    },
    "COMB": {
        "ipa": "koʊm",
        "pos": "noun",
        "definition": "A hexagonal wax cellular structure built by bees to store honey and rear larvae; a honeycomb.",
        "etymology": "From Old English camb ('comb, crest'), transferred metaphorically to the serrated, ribbed wax cells of beehives.",
        "sentence": "The beekeeper gently lifted the wooden frame to inspect the golden comb brimming with fresh nectar."
    },
    "HONEY": {
        "ipa": "ˈhʌni",
        "pos": "noun",
        "definition": "A sweet, golden viscous substance produced by bees from floral nectar; also a popular condiment and term of endearment.",
        "etymology": "From Old English hunig, a Proto-Germanic heritage word related to German Honig and Dutch honing.",
        "sentence": "Worker bees convert regurgitated floral nectar into sweet honey stored within hexagonal wax cells."
    },
    "VENOM": {
        "ipa": "ˈvɛnəm",
        "pos": "noun",
        "definition": "A toxic chemical liquid secreted by animals and injected via sting or bite; the defensive peptide payload in bee stings.",
        "etymology": "From Old French venim, from Latin venenum ('poison, potion, magical charm'), related to Venus ('desire, love').",
        "sentence": "Apitherapy researchers study bee venom peptides like melittin for their unique anti-inflammatory properties."
    },
    "DIJON": {
        "ipa": "diːˈʒɒ̃, diːˈʒɒn",
        "pos": "proper noun",
        "definition": "The historic capital city of the Burgundy region in eastern France, renowned worldwide for its traditional prepared mustard.",
        "etymology": "From Gallo-Roman Dibio, likely derived from a Celtic word meaning 'sacred fountain' or 'confluence of streams'.",
        "sentence": "Dijon is celebrated for its medieval ducal palaces and centuries-old culinary tradition of tangy wine mustards."
    },
    "NICE": {
        "ipa": "niːs",
        "pos": "proper noun / adjective",
        "definition": "The sun-drenched capital of the French Riviera on the Mediterranean coast; also an adjective meaning pleasant.",
        "etymology": "The French city derives from ancient Greek Nikaia ('victorious city'), named in honor of a battle victory over the Ligurians.",
        "sentence": "Strolling along the Promenade des Anglais in Nice provides panoramic views of the turquoise Mediterranean sea."
    },
    "TOURS": {
        "ipa": "tuːr",
        "pos": "proper noun / noun",
        "definition": "A historic French city on the Loire River known for pristine spoken French; also plural noun for sightseeing journeys.",
        "etymology": "From the Gaulish Celtic tribe known as the Turones, who inhabited the fertile valley of the Loire before Roman conquest.",
        "sentence": "The historic city of Tours serves as the cultural gateway for visitors exploring the grand châteaux of the Loire Valley."
    },
    "DEEP": {
        "ipa": "diːp",
        "pos": "adjective / adverb",
        "definition": "Extending far down from the surface; forms the compound cooking technique 'deep fry'.",
        "etymology": "From Old English dēop ('deep, profound, solemn'), a common Germanic root found in German tief and Dutch diep.",
        "sentence": "They submerged the coated dough in hot bubbling oil to deep fry the dessert to golden perfection."
    },
    "FRENCH": {
        "ipa": "frɛntʃ",
        "pos": "adjective / noun",
        "definition": "Relating to France; forms the beloved culinary side dish 'French fry' (crisp fried potato batons).",
        "etymology": "From Old English frencisc ('Frankish, French'), derived from the Germanic tribe name Franc ('the fierce, free ones').",
        "sentence": "A piping hot basket of salted French fry potatoes accompanied every burger order at the local diner."
    },
    "SMALL": {
        "ipa": "smɔːl",
        "pos": "adjective / noun",
        "definition": "Little in size; forms the colloquial idiom 'small fry' referring to minor, insignificant individuals or young fish.",
        "etymology": "From Old English smæl ('slender, narrow, small'), cognate with Dutch smal and German schmal ('narrow').",
        "sentence": "The detective ignored the small fry street dealers and focused his entire investigation on the cartel boss."
    },
    "VOCAL": {
        "ipa": "ˈvoʊkəl",
        "pos": "adjective / noun",
        "definition": "Relating to the voice or speech; forms 'vocal fry' (the lowest register of the human voice, characterized by creaky phonation).",
        "etymology": "From Latin vocalis ('sounding, having a voice'), derived from vox ('voice'), from Proto-Indo-European *wekʷ- ('to speak').",
        "sentence": "Linguists analyze vocal fry to understand modern conversational cadence and subharmonic acoustic patterns."
    },
    # 2026-11-17 (Puzzle #1255)
    "ASSEMBLE": {
        "ipa": "əˈsɛmbəl",
        "pos": "verb",
        "definition": "To come together in a single place as a group or body; to convene.",
        "etymology": "From Old French assembler ('to bring together'), from Latin assimulare ('to make similar, bring together').",
        "sentence": "The town council will assemble in the main hall tonight for the annual budget review."
    },
    "COME TOGETHER": {
        "ipa": "kʌm təˈɡɛðər",
        "pos": "phrasal verb / idiom",
        "definition": "To convene, unite, or congregate as a collective body; iconic opening track of Abbey Road.",
        "etymology": "From Old English cuman + togædere, expressing physical convergence; also immortalized by The Beatles in 1969.",
        "sentence": "Neighbors come together every summer to plant fresh flowers across the community park."
    },
    "FLOCK": {
        "ipa": "flɒk",
        "pos": "verb / noun",
        "definition": "To congregate or travel in large numbers toward a common destination; a gathering of birds.",
        "etymology": "From Old English flocc ('crowd, troop, band'), describing a dense assembly of creatures moving together.",
        "sentence": "Thousands of excited fans flock to the stadium gates hours before the opening kickoff."
    },
    "GATHER": {
        "ipa": "ˈɡæðər",
        "pos": "verb",
        "definition": "To bring together or convene into one group, collection, or location.",
        "etymology": "From Old English gaderian ('to unite, assemble'), related to 'together' and German gatten.",
        "sentence": "Family members gather around the fireplace on chilly autumn evenings to share stories."
    },
    "BLACKBIRD": {
        "ipa": "ˈblækbɜːrd",
        "pos": "noun",
        "definition": "A common thrush with glossy black plumage; one of the 24 baked in a pie in 'Sing a Song of Sixpence'.",
        "etymology": "From Old English blæc + bridd; celebrated in traditional 18th-century English nursery counting rhymes.",
        "sentence": "Four and twenty blackbirds were famously baked into a pie in the classic nursery rhyme."
    },
    "PIE": {
        "ipa": "paɪ",
        "pos": "noun",
        "definition": "A baked dish with a pastry dough crust and filling; the dish containing blackbirds in 'Sing a Song of Sixpence'.",
        "etymology": "From Middle English pie, possibly related to Latin pica ('magpie'), referring to the diverse collection of ingredients.",
        "sentence": "When the pie was opened, the blackbirds began to sing before the royal court."
    },
    "RYE": {
        "ipa": "raɪ",
        "pos": "noun",
        "definition": "A hardy cereal grain; the pocketful carried by the singer in 'Sing a Song of Sixpence'.",
        "etymology": "From Old English ryge, a Germanic grain cultivated since antiquity for robust breadmaking and brewing.",
        "sentence": "A pocket full of rye was gathered as payment for the singers in the old nursery verse."
    },
    "SIXPENCE": {
        "ipa": "ˈsɪkspəns",
        "pos": "noun",
        "definition": "A historical British silver coin worth six pennies; the subject of the traditional nursery rhyme.",
        "etymology": "First minted in 1551 under Edward VI; featured prominently in British folklore as a lucky keepsake.",
        "sentence": "The rhyme sings of sixpence, a pocket of rye, and two dozen birds set before the king."
    },
    "AIRPLANE": {
        "ipa": "ˈɛərpleɪn",
        "pos": "noun / proper noun",
        "definition": "A fixed-wing aircraft; the landmark 1980 spoof comedy film titled with an exclamation mark ('Airplane!').",
        "etymology": "North American variation of aeroplane (Greek aēr + planos); popularized as a cinema title punctuated with '!'.",
        "sentence": "The deadpan comedy film 'Airplane!' became a cultural milestone for rapid-fire visual gags."
    },
    "HELP": {
        "ipa": "hɛlp",
        "pos": "verb / proper noun",
        "definition": "To give assistance; title of the classic 1965 musical comedy film starring The Beatles ('Help!').",
        "etymology": "From Old English helpan ('to assist, benefit'); stylized with an emphatic exclamation point in pop cinema.",
        "sentence": "The Beatles starred in the globetrotting comedy adventure 'Help!' alongside its hit soundtrack."
    },
    "SHAZAM": {
        "ipa": "ʃəˈzæm",
        "pos": "interjection / proper noun",
        "definition": "A magic transformation command; title of the 2019 superhero action-comedy film ('Shazam!').",
        "etymology": "Coined in 1940 as an acronym for Solomon, Hercules, Atlas, Zeus, Achilles, and Mercury.",
        "sentence": "The cinematic release 'Shazam!' followed a teenager who gained demigod powers upon speaking the magic word."
    },
    "THEM": {
        "ipa": "ðɛm",
        "pos": "pronoun / proper noun",
        "definition": "Third-person plural pronoun; title of the iconic 1954 sci-fi monster thriller ('Them!').",
        "etymology": "From Old Norse þeim; featured on historic movie posters warning of giant mutated desert ants.",
        "sentence": "The 1954 monster classic 'Them!' was one of the earliest films to explore nuclear radiation fallout."
    },
    "KINGPIN": {
        "ipa": "ˈkɪŋpɪn",
        "pos": "noun",
        "definition": "The central head pin in bowling; also a leader, ending in the ten-pin bowling term 'pin'.",
        "etymology": "From Middle English king + pin; 19th-century bowling lane terminology applied to essential leadership.",
        "sentence": "Knocking down the kingpin cleanly is crucial for scoring a strike in competitive bowling."
    },
    "MASKED BALL": {
        "ipa": "mæskt bɔːl",
        "pos": "noun phrase",
        "definition": "A formal dance where guests wear masks; concludes with the ten-pin bowling term 'ball'.",
        "etymology": "From French bal masqué, originating in 15th-century carnival pageantry; ending in the word ball.",
        "sentence": "Guests arrived at the grand masked ball draped in Venetian capes and velvet disguises."
    },
    "PENNY LANE": {
        "ipa": "ˈpɛni leɪn",
        "pos": "proper noun / phrase",
        "definition": "A famous Liverpool street and Beatles song; concludes with the ten-pin bowling term 'lane'.",
        "etymology": "Named after 18th-century Liverpool merchant James Penny; immortalized in the 1967 song.",
        "sentence": "Penny Lane draws music historians to Liverpool, while cleverly ending in a ten-pin bowling lane."
    },
    "VALLEY": {
        "ipa": "ˈvæli",
        "pos": "noun",
        "definition": "A low stretch of land between hills; wordplay term that ends in the bowling word 'alley'.",
        "etymology": "From Old French valee, from Latin vallis; contains the exact spelling and sound of a bowling alley.",
        "sentence": "A river carved a fertile valley between the peaks, hiding the bowling term 'alley' at its end."
    },
    # 2026-11-14 (Puzzle #1252)
    "ADVANCED": {
        "ipa": "ədˈvænst",
        "pos": "adjective",
        "definition": "Far on or ahead in development, complexity, or progress; cutting-edge.",
        "etymology": "From Old French avancier ('to move forward'), rooted in Latin abante ('from before').",
        "sentence": "The lab introduced an advanced diagnostic tool that cut processing time in half."
    },
    "FOREMOST": {
        "ipa": "ˈfɔːrmoʊst",
        "pos": "adjective",
        "definition": "Most prominent in rank, importance, or position; leading the field.",
        "etymology": "From Old English formest, a double superlative meaning 'earliest or most in front.'",
        "sentence": "She is widely regarded as the foremost authority on medieval linguistics."
    },
    "MODERN": {
        "ipa": "ˈmɒdərn",
        "pos": "adjective",
        "definition": "Relating to the present or recent times; characterized by up-to-date techniques or ideas.",
        "etymology": "From Late Latin modernus ('of today'), derived from Latin modo ('just now').",
        "sentence": "Modern architecture often favors open floor plans and natural light."
    },
    "PROGRESSIVE": {
        "ipa": "prəˈɡrɛsɪv",
        "pos": "adjective",
        "definition": "Happening or developing gradually; favoring new ideas, innovation, or reform.",
        "etymology": "From Latin progressus ('a going forward'), from pro- ('forward') + gradi ('to walk').",
        "sentence": "The company adopted a progressive remote-work policy ahead of its competitors."
    },
    "CAMPUS": {
        "ipa": "ˈkæmpəs",
        "pos": "noun",
        "definition": "The grounds and buildings of a university, college, hospital, or corporate institution.",
        "etymology": "From Latin campus ('open field or plain'), first used for Princeton University's grounds in 1774.",
        "sentence": "New students toured the brick walkways of the main campus before orientation."
    },
    "CENTER": {
        "ipa": "ˈsɛntər",
        "pos": "noun",
        "definition": "A building, facility, or hub dedicated to a particular public, cultural, or research activity.",
        "etymology": "From Greek kentron ('sharp point, stationary point of a compass') via Latin centrum.",
        "sentence": "The community arts center hosts weekend pottery and painting workshops."
    },
    "COMPLEX": {
        "ipa": "ˈkɒmplɛks",
        "pos": "noun",
        "definition": "A group of similar or interconnected buildings sharing a common site and purpose.",
        "etymology": "From Latin complexus ('woven together'), from com- ('together') + plectere ('to braid').",
        "sentence": "The new athletic complex includes an indoor track, pool, and tennis courts."
    },
    "FACILITY": {
        "ipa": "fəˈsɪlɪti",
        "pos": "noun",
        "definition": "A place, amenity, or piece of equipment provided for a particular institutional purpose.",
        "etymology": "From Latin facilis ('easy to do'), originally meaning ease before evolving to mean a helpful building.",
        "sentence": "Engineers tested the prototype inside a climate-controlled research facility."
    },
    "CHESS": {
        "ipa": "tʃɛs",
        "pos": "noun",
        "definition": "A two-player abstract strategy board game played on an 8x8 checkered grid of 64 squares.",
        "etymology": "From Old French esches, plural of eschec ('check'), ultimately from Persian shah ('king').",
        "sentence": "Opening with the queen's pawn is a classic strategy in tournament chess."
    },
    "GO": {
        "ipa": "ɡoʊ",
        "pos": "noun",
        "definition": "An ancient East Asian strategy board game where two players surround territory using black and white stones.",
        "etymology": "Borrowed from Japanese igo ('surrounding board game'), derived from Middle Chinese weiqi.",
        "sentence": "Despite simple placement rules, the game of Go has more legal board positions than atoms in the universe."
    },
    "OTHELLO": {
        "ipa": "oʊˈθɛloʊ",
        "pos": "noun",
        "definition": "A classic two-player strategy board game played with reversible black-and-white discs (also called Reversi).",
        "etymology": "Trademarked in 1971 by Goro Hasegawa, named after Shakespeare's play featuring dramatic reversals.",
        "sentence": "One clever corner move in Othello can flip an entire row of your opponent's discs."
    },
    "STRATEGO": {
        "ipa": "strəˈtiːɡoʊ",
        "pos": "noun",
        "definition": "A classic two-player strategy board game of hidden ranks, capture, and capturing the opponent's flag.",
        "etymology": "Derived from Greek strategos ('military commander'), popularized as a board game in the mid-20th century.",
        "sentence": "In Stratego, placing a bomb piece near your flag protects it from reckless scouts."
    },
    "BATTLE": {
        "ipa": "ˈbætəl",
        "pos": "noun",
        "definition": "Wordplay: 'RATTLE' (baby toy) with its first letter changed from R to B.",
        "etymology": "Standard word means combat (Latin battuere, 'to beat'), used here as a letter-swap decoy for a baby's rattle.",
        "sentence": "Swap the 'B' back to 'R' and BATTLE becomes RATTLE—the noisy baby toy hidden in today's Purple tier."
    },
    "MARRIAGE": {
        "ipa": "ˈmærɪdʒ",
        "pos": "noun",
        "definition": "Wordplay: 'CARRIAGE' (baby stroller/pram) with its first letter changed from C to M.",
        "etymology": "Standard word means matrimony (Old French mariage), used here as a first-letter swap for a baby carriage.",
        "sentence": "Change 'M' back to 'C' and MARRIAGE turns into CARRIAGE, completing the baby gear wordplay."
    },
    "MOTTLE": {
        "ipa": "ˈmɒtəl",
        "pos": "verb",
        "definition": "Wordplay: 'BOTTLE' (baby milk bottle) with its first letter changed from B to M.",
        "etymology": "Standard verb means to mark with spots or blotches; here it disguises a baby's bottle via a single-letter shift.",
        "sentence": "Replacing the opening 'M' with 'B' transforms MOTTLE into BOTTLE."
    },
    "TRIB": {
        "ipa": "trɪb",
        "pos": "noun",
        "definition": "Wordplay: 'CRIB' (baby bed) with its first letter changed from C to T.",
        "etymology": "Short for tribune or printing term; here it serves as a one-letter disguise for a baby's crib.",
        "sentence": "Swap 'T' for 'C' and TRIB reveals CRIB, finishing the four-item baby gear set."
    },
    # 2026-11-13 (Puzzle #1251)
    "BROWSE": {
        "ipa": "braʊz",
        "pos": "verb",
        "definition": "To scan, read, or look through text, websites, or catalog entries casually.",
        "etymology": "From Old French brouster ('to nibble on young shoots/twigs'); shifted to casual reading.",
        "sentence": "He opened a new browser tab to browse through the latest technology headlines."
    },
    "SCROLL": {
        "ipa": "skroʊl",
        "pos": "verb",
        "definition": "To move smoothly through digital content on a display screen vertically or horizontally.",
        "etymology": "From Old French escrouele ('roll of parchment'); modern digital computing usage from the 1970s.",
        "sentence": "She used her thumb to scroll down the interactive article on her tablet."
    },
    "SEARCH": {
        "ipa": "sɜːrtʃ",
        "pos": "verb",
        "definition": "To look into or through carefully in order to find something, especially online.",
        "etymology": "From Old French cerchier, from Latin circare ('to go about in a circle').",
        "sentence": "Type your query into the search engine to find the exact historical documents."
    },
    "SURF": {
        "ipa": "sɜːrf",
        "pos": "verb",
        "definition": "To navigate casually from one webpage or digital channel to another; to surf the internet.",
        "etymology": "Originally riding ocean waves; popularized as 'surfing the Internet' by Jean Armour Polly in 1992.",
        "sentence": "During his lunch break, he liked to surf the web for vintage vinyl records."
    },
    "COVERAGE": {
        "ipa": "ˈkʌv.ər.ɪdʒ",
        "pos": "noun",
        "definition": "The reporting of news and events in broadcast, print, or digital media.",
        "etymology": "From Old French covrir ('to cover') + suffix -age; journalism sense emerged in the early 20th century.",
        "sentence": "The international news network provided live coverage of the diplomatic summit."
    },
    "EXPOSURE": {
        "ipa": "ɪkˈspoʊ.ʒər",
        "pos": "noun",
        "definition": "Public attention, visibility, or promotional reach across journalistic media.",
        "etymology": "From Latin exponere ('to set forth, expose') via Old French.",
        "sentence": "Winning the independent film festival gave the young director nationwide media exposure."
    },
    "PRESS": {
        "ipa": "prɛs",
        "pos": "noun",
        "definition": "Journalists, news organizations, and broadcasting publications collectively.",
        "etymology": "From Old French presse, referring to Gutenberg's mechanical printing press.",
        "sentence": "The mayor held a conference with members of the local press at city hall."
    },
    "PUBLICITY": {
        "ipa": "pʌbˈlɪs.ə.ti",
        "pos": "noun",
        "definition": "Notice, media attention, or promotional visibility given to someone or something.",
        "etymology": "From French publicité, from Latin publicus ('of the people').",
        "sentence": "The charity concert generated widespread positive publicity for the community hospital."
    },
    "BARGE": {
        "ipa": "bɑːrdʒ",
        "pos": "noun",
        "definition": "A long, flat-bottomed freight vessel carrying cargo along rivers and canals, towed by tugboats.",
        "etymology": "From Old French barge, from Late Latin barga; towed transport vessel.",
        "sentence": "A heavy industrial tugboat towed the gravel barge down the wide river."
    },
    "GLIDER": {
        "ipa": "ˈɡlaɪ.dər",
        "pos": "noun",
        "definition": "A light, motorless fixed-wing aircraft designed to soar smoothly after being towed aloft.",
        "etymology": "From Old English glīdan ('to glide smoothly') + agent suffix -er.",
        "sentence": "A tow plane pulled the sailplane glider up to four thousand feet before releasing the cable."
    },
    "TRAILER": {
        "ipa": "ˈtreɪ.lər",
        "pos": "noun",
        "definition": "An unpowered vehicle or cargo compartment pulled behind a truck or car.",
        "etymology": "From Middle English trailen ('to drag along behind'), from Old French trailler.",
        "sentence": "They hitched the camper trailer to the back of their SUV for the mountain road trip."
    },
    "WATER SKIER": {
        "ipa": "ˈwɔː.tər ˌskiː.ər",
        "pos": "noun",
        "definition": "A sports participant towed behind a motorboat skimming across water on skis.",
        "etymology": "Compound of water + Norwegian ski ('split length of wood'); modern towed sport.",
        "sentence": "The skilled water skier cut back and forth across the motorboat's wake."
    },
    "FREEZE": {
        "ipa": "friːz",
        "pos": "noun",
        "definition": "A sudden, painful headache caused by eating cold food too quickly; Brain Freeze.",
        "etymology": "From Old English frēosan; 'brain freeze' coined in 1991 for sphenopalatine ganglioneuralgia.",
        "sentence": "Gulping the ice cream too fast gave him a sudden, hilarious brain freeze."
    },
    "TEASER": {
        "ipa": "ˈtiː.zər",
        "pos": "noun",
        "definition": "A challenging riddle, puzzle, or intellectual problem designed to test wit; Brain Teaser.",
        "etymology": "From Old English tǣsan ('to tease, shred, irritate'); puzzle sense popular in 20th century.",
        "sentence": "Today's Connections grid proved to be a delightfully tricky brain teaser."
    },
    "TRUST": {
        "ipa": "trʌst",
        "pos": "noun",
        "definition": "A specialized group of expert advisors, scholars, or intellectuals; Brain Trust.",
        "etymology": "Originally coined in 1932 to describe Franklin D. Roosevelt's close circle of academic advisors.",
        "sentence": "The hospital assembled a leading brain trust of neurologists to design the research center."
    },
    "WAVES": {
        "ipa": "weɪvz",
        "pos": "noun",
        "definition": "Electrical impulses generated by neural activity in the cortex; Brain Waves.",
        "etymology": "From Old English wafian ('to wave, oscillate'); biological waves discovered via EEG in 1924.",
        "sentence": "The sleep laboratory recorded alpha and delta brain waves throughout the night."
    },
    # 2026-11-15 (Puzzle #1253)
    "ALL-TIME": {
        "ipa": "ˈɔːl.taɪm",
        "pos": "adjective",
        "definition": "Surpassing all others across history; unmatched or unparalleled of its kind.",
        "etymology": "From Old English eall + tīma, forming a compound descriptor of historical supremacy.",
        "sentence": "The track star set an all-time record in the state championship hundred-meter sprint."
    },
    "HISTORIC": {
        "ipa": "hɪˈstɔːr.ɪk",
        "pos": "adjective",
        "definition": "Famous or important in history; having great, lasting significance.",
        "etymology": "From Latin historicus, from Greek historikos ('of inquiry or narrative').",
        "sentence": "The two nations signed a historic peace treaty after months of intense negotiation."
    },
    "RECORD": {
        "ipa": "ˈrɛk.ərd",
        "pos": "adjective",
        "definition": "Surpassing any previous achievement, measurement, or recorded benchmark.",
        "etymology": "From Old French recorder ('to remember, cite'), from Latin recordari ('call to mind').",
        "sentence": "The movie opened to record ticket sales across thousands of theaters nationwide."
    },
    "UNPRECEDENTED": {
        "ipa": "ʌnˈprɛs.ɪ.dɛn.tɪd",
        "pos": "adjective",
        "definition": "Never done, known, or experienced before; without prior parallel or example.",
        "etymology": "From un- ('not') + precedent (from Latin praecedere, 'to go before').",
        "sentence": "Scientists observed an unprecedented atmospheric anomaly high above the polar ice cap."
    },
    "DRESS CODE": {
        "ipa": "ˈdrɛs koʊd",
        "pos": "noun",
        "definition": "A prescribed set of rules regarding attire for a specific event, ceremony, or venue.",
        "etymology": "From Old French drecier ('to arrange') + Latin codex ('book of laws').",
        "sentence": "The wedding invitation specified a black-tie dress code for the evening reception."
    },
    "REGISTRY": {
        "ipa": "ˈrɛdʒ.ɪ.stri",
        "pos": "noun",
        "definition": "A curated gift wish-list maintained at a department store or website for wedding guests.",
        "etymology": "From Medieval Latin registrum ('written book of records, catalogue').",
        "sentence": "The couple set up an online wedding registry featuring kitchenware and home decor."
    },
    "RSVP": {
        "ipa": "ˌɑːr.ɛs.viːˈpiː",
        "pos": "noun",
        "definition": "An invitation response indicating whether one will attend; from French 'répondez s'il vous plaît'.",
        "etymology": "Acronym for French 'répondez s'il vous plaît' ('please reply').",
        "sentence": "Guests were asked to RSVP on the wedding website by the first of next month."
    },
    "TRAVEL": {
        "ipa": "ˈtræv.əl",
        "pos": "noun",
        "definition": "The logistics, accommodations, and flight details arranged for destination wedding attendees.",
        "etymology": "From Old French travailler ('to toil, labor, journey'), originally relating to strenuous journeying.",
        "sentence": "The wedding website included a dedicated travel page recommending local hotels and shuttles."
    },
    "ASTRAL": {
        "ipa": "ˈæs.trəl",
        "pos": "adjective",
        "definition": "Pertaining to, coming from, or resembling the stars; in mysticism, the astral plane.",
        "etymology": "From Late Latin astralis, from Greek astron ('star').",
        "sentence": "Ancient philosophers believed the soul traversed the astral plane during deep meditation."
    },
    "CARTESIAN": {
        "ipa": "kɑːrˈtiː.ʒən",
        "pos": "adjective",
        "definition": "Relating to René Descartes and his coordinate system; the Cartesian plane.",
        "etymology": "Named in honor of French mathematician and philosopher René Descartes (1596–1650).",
        "sentence": "In algebra, students plotted linear equations across the two-dimensional Cartesian plane."
    },
    "INCLINED": {
        "ipa": "ɪnˈklaɪnd",
        "pos": "adjective",
        "definition": "Leaning or sloping at an angle relative to the horizontal; an inclined plane.",
        "etymology": "From Latin inclinare ('to bend, lean towards'), from in- + clinare ('to slope').",
        "sentence": "An inclined plane is one of the classic simple machines used to lift heavy loads."
    },
    "JET": {
        "ipa": "dʒɛt",
        "pos": "noun",
        "definition": "A high-speed aircraft powered by turbine engines; a jet plane.",
        "etymology": "From Old French jeter ('to throw, cast forth'), from Latin jactare.",
        "sentence": "Passengers boarded the transcontinental jet plane for a direct flight to London."
    },
    "ARCHIVE": {
        "ipa": "ˈɑːr.kaɪv",
        "pos": "noun",
        "definition": "A collection of historical records or documents; wordplay ending in CHIVE (allium).",
        "etymology": "From Greek archeia ('public records'), from arche ('beginning, rule'); ends in CHIVE.",
        "sentence": "Historians preserved the fragile manuscript inside the climate-controlled city archive."
    },
    "OCTONION": {
        "ipa": "ɒkˈtoʊ.ni.ən",
        "pos": "noun",
        "definition": "An 8-dimensional algebraic number system extending quaternions; wordplay ending in ONION (allium).",
        "etymology": "From Latin octo ('eight') + mathematical suffix -nion; cleverly ends in the vegetable ONION.",
        "sentence": "Theoretical physicists study octonions when modeling quantum symmetries in higher dimensions."
    },
    "RAPSCALLION": {
        "ipa": "ræpˈskæl.jən",
        "pos": "noun",
        "definition": "A mischievous, rascal, or roguish troublemaker; wordplay ending in SCALLION (allium).",
        "etymology": "17th-century alteration of rascallion, from rascal; cleverly ends in the vegetable SCALLION.",
        "sentence": "The playful puppy acted like a little rapscallion, hiding slippers under the living room sofa."
    },
    "SLEEK": {
        "ipa": "sliːk",
        "pos": "adjective",
        "definition": "Smooth, glossy, and streamlined in design or coat; wordplay ending in LEEK (allium).",
        "etymology": "Middle English variant of slick ('smooth, polished'); cleverly ends in the vegetable LEEK.",
        "sentence": "The new electric sports car featured a sleek aerodynamic silhouette and polished alloy wheels."
    },
    # 2026-11-16 (Puzzle #1254)
    "BLOCKBUSTER": {
        "ipa": "ˈblɒkˌbʌs.tər",
        "pos": "noun",
        "definition": "A highly popular and financially successful movie or entertainment production; Summer Blockbuster.",
        "etymology": "Originally a high-explosive bomb in WWII; adopted in the 1950s for box-office smashes.",
        "sentence": "Families lined up around the block to see the new summer blockbuster on opening night."
    },
    "CAMP": {
        "ipa": "kæmp",
        "pos": "noun",
        "definition": "A place providing outdoor lodging, recreation, or specialized instruction for youths; Summer Camp.",
        "etymology": "From Latin campus ('field, open country'); modern sense refers to vacation camps.",
        "sentence": "Every July, she packed her backpack and boarded the bus for summer camp in the mountains."
    },
    "SAUSAGE": {
        "ipa": "ˈsɔː.sɪdʒ",
        "pos": "noun",
        "definition": "A seasoned, cured, or smoked minced meat encased in a cylindrical skin; Summer Sausage.",
        "etymology": "From Old Northern French saussiche, from Late Latin salsicia (from sal, 'salt').",
        "sentence": "He sliced sharp cheddar cheese and smoked summer sausage for the afternoon picnic."
    },
    "SCHOOL": {
        "ipa": "skuːl",
        "pos": "noun",
        "definition": "An academic session or educational program held during the summer recess; Summer School.",
        "etymology": "From Greek schole ('leisure, place for discussion') via Latin schola.",
        "sentence": "He enrolled in an intensive summer school mathematics seminar to get ahead for autumn."
    },
    "CHICKEN": {
        "ipa": "ˈtʃɪk.ɪn",
        "pos": "noun",
        "definition": "A youthful, inexperienced person; often in the idiom 'no spring chicken'.",
        "etymology": "From Old English cycen, diminutive of cocc ('cock'); idiom dates to early 18th century.",
        "sentence": "Though he celebrated his seventieth birthday, he joked that he was still no spring chicken."
    },
    "CLEANING": {
        "ipa": "ˈkliː.nɪŋ",
        "pos": "noun",
        "definition": "A thorough, deep scouring and organizing of a house or room; Spring Cleaning.",
        "etymology": "From Old English clǣne ('free from dirt') + verbal noun suffix -ing.",
        "sentence": "On the first warm Saturday of April, the whole family tackled annual spring cleaning."
    },
    "ONION": {
        "ipa": "ˈʌn.jən",
        "pos": "noun",
        "definition": "An edible bulb with pungent taste, especially an immature scallion or green onion; Spring Onion.",
        "etymology": "From Old French oignon, from Latin unio ('unity, single large pearl/onion').",
        "sentence": "She chopped fresh spring onion to garnish the steaming bowl of ginger noodle soup."
    },
    "WATER": {
        "ipa": "ˈwɔː.tər",
        "pos": "noun",
        "definition": "Pure mineral water sourced directly from an underground natural spring; Spring Water.",
        "etymology": "From Old English wæter, of Proto-Germanic origin, related to wet.",
        "sentence": "Hikers refilled their bottles with crisp, chilled spring water flowing from the mountain stream."
    },
    "GARDEN": {
        "ipa": "ˈɡɑːr.dən",
        "pos": "noun",
        "definition": "A glass-enclosed building or conservatory with decorative plants, or an indoor sports arena; Winter Garden.",
        "etymology": "From Old French jardin, of Germanic origin; winter garden popular in Victorian architecture.",
        "sentence": "Visitors enjoyed afternoon tea inside the sunlit glass pavilion of the historical winter garden."
    },
    "GLOVES": {
        "ipa": "ɡlʌvz",
        "pos": "noun",
        "definition": "Insulated hand coverings with separate sheaths for each finger; Winter Gloves.",
        "etymology": "From Old English glōf, of Proto-Germanic origin.",
        "sentence": "Before stepping into the blizzard, she pulled on thick fleece-lined winter gloves."
    },
    "MELON": {
        "ipa": "ˈmɛl.ən",
        "pos": "noun",
        "definition": "A large, pale green Chinese winter gourd eaten as a vegetable in soups; Winter Melon.",
        "etymology": "From Old French melon, from Late Latin melo, short for melopepo ('apple-shaped gourd').",
        "sentence": "The chef simmered braised winter melon with shiitake mushrooms in a savory broth."
    },
    "WONDERLAND": {
        "ipa": "ˈwʌn.dərˌlænd",
        "pos": "noun",
        "definition": "A place of wonderful beauty, enchantment, or snowy splendor; Winter Wonderland.",
        "etymology": "From Old English wundor ('marvel') + land; popularized in the classic 1934 holiday ballad.",
        "sentence": "An overnight snowfall transformed the pine forest into a serene winter wonderland."
    },
    "ASLEEP": {
        "ipa": "əˈsliːp",
        "pos": "adjective",
        "definition": "In or into a state of sleep; idiomatically to 'fall asleep'.",
        "etymology": "From Middle English on slepe ('in a state of sleep').",
        "sentence": "Exhausted after the long hike, he fell asleep as soon as his head touched the pillow."
    },
    "FOLIAGE": {
        "ipa": "ˈfoʊ.li.ɪdʒ",
        "pos": "noun",
        "definition": "Plant leaves collectively, especially the vibrant autumn leaf change; Fall Foliage.",
        "etymology": "From Middle French feuillage, from feuille ('leaf'), from Latin folia.",
        "sentence": "Tourists flocked to Vermont to admire the brilliant red and gold colors of the fall foliage."
    },
    "GUY": {
        "ipa": "ɡaɪ",
        "pos": "noun",
        "definition": "A person who is blamed or takes the fall for someone else's mistake or crime; Fall Guy.",
        "etymology": "American slang from the late 19th century, referring to taking the 'fall' (arrest/blame).",
        "sentence": "The corrupt executive tried to make the junior accountant the fall guy for the missing funds."
    },
    "IN LOVE": {
        "ipa": "ɪn lʌv",
        "pos": "phrase",
        "definition": "Experiencing deep romantic affection or infatuation; to 'fall in love'.",
        "etymology": "From Old English lufu; the idiom 'to fall in love' emerged in the 15th century.",
        "sentence": "They realized they were falling in love during long evening walks along the river."
    },
}


def _merge_auto_staged_lexicon() -> None:
    """Merge 100% local Ollama auto-staged entries from curated_daily_metadata.json into BUILTIN_LEXICON."""
    root = Path(__file__).resolve().parent
    meta_file = root / "curated_daily_metadata.json"
    if not meta_file.exists():
        return
    try:
        store = json.loads(meta_file.read_text(encoding="utf-8").lstrip("\ufeff"))
        puzzles = store.get("puzzles", {})
        if not isinstance(puzzles, dict):
            return
        active_date = ""
        dp = root / "daily_puzzle.json"
        if dp.exists():
            try:
                active_date = str(json.loads(dp.read_text(encoding="utf-8")).get("date", "")).strip()
            except Exception:
                pass
        ordered_dates = sorted(k for k in puzzles.keys() if k != active_date)
        if active_date and active_date in puzzles:
            ordered_dates.append(active_date)
        for dt_key in ordered_dates:
            lex = puzzles.get(dt_key, {}).get("lexicon", {})
            if isinstance(lex, dict):
                for w, entry in lex.items():
                    if isinstance(entry, dict) and (dt_key == active_date or str(w).upper() not in BUILTIN_LEXICON):
                        BUILTIN_LEXICON[str(w).upper()] = entry
    except Exception:
        pass


_merge_auto_staged_lexicon()


def _fetch_dictionary_entry(word: str) -> Dict[str, str]:
    """Query free dictionaryapi.dev for authentic definition, IPA, POS, and example sentence."""
    clean_w = word.strip().lower()
    if " " in clean_w:
        return {}
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{urllib.request.quote(clean_w)}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ConnectionsAssistant/1.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            if resp.status != 200:
                return {}
            payload = json.loads(resp.read().decode("utf-8"))
            if not isinstance(payload, list) or not payload:
                return {}
            entry = payload[0]
            ipa = entry.get("phonetic", "")
            if not ipa:
                for p in entry.get("phonetics", []):
                    if p.get("text"):
                        ipa = p["text"]
                        break
            meanings = entry.get("meanings", [])
            pos = meanings[0].get("partOfSpeech", "word") if meanings else "word"
            definition = ""
            sentence = ""
            for m in meanings:
                for d in m.get("definitions", []):
                    if not definition and d.get("definition"):
                        definition = d["definition"]
                    if not sentence and d.get("example"):
                        sentence = d["example"]
                    if definition and sentence:
                        break
                if definition and sentence:
                    break
            origin = entry.get("origin", "")
            if definition:
                return {
                    "ipa": ipa.strip("/[] "),
                    "pos": pos,
                    "definition": definition,
                    "etymology": origin,
                    "sentence": sentence,
                }
    except Exception:
        return {}
    return {}


def get_lexicon_data(root_dir: Path, puzzle_words: list[str] | None = None) -> Dict[str, Dict[str, str]]:
    """Combine BUILTIN_LEXICON, CURATED_LEXICON, local cache, and live DictionaryAPI lookups."""
    merged: Dict[str, Dict[str, str]] = {}

    cache_file = root_dir / "word_lexicon_cache.json"
    if cache_file.exists():
        try:
            merged.update(json.loads(cache_file.read_text(encoding="utf-8")))
        except Exception:
            pass

    try:
        import sys
        sys.path.append(str(root_dir))
        from generate_daily_deep_dive import CURATED_LEXICON
        merged.update(CURATED_LEXICON)
    except Exception:
        pass

    merged.update(BUILTIN_LEXICON)

    if puzzle_words:
        updated_cache = False
        for w in puzzle_words:
            wu = w.strip().upper()
            if wu not in merged:
                fetched = _fetch_dictionary_entry(wu)
                if fetched:
                    merged[wu] = fetched
                    updated_cache = True
        if updated_cache:
            try:
                cache_file.write_text(json.dumps(merged, indent=2), encoding="utf-8")
            except Exception:
                pass

    return merged


def generate_lexical_accordion_html(puzzle_data: Dict[str, Any], root_dir: Path) -> str:
    """Generate the full-width <details class="lexical-accordion"> block without repetitive boilerplate."""
    categories = puzzle_data.get("categories", [])
    all_words = [w for c in categories for w in c.get("words", [])]
    curated = get_lexicon_data(root_dir, puzzle_words=all_words)

    tier_styles = [
        ("yellow", "🟨 TIER 1 &bull; EASIEST", "Direct Synonyms &amp; Clear Match"),
        ("green",  "🟩 TIER 2 &bull; MEDIUM",  "Shared Real-World Context"),
        ("blue",   "🟦 TIER 3 &bull; HARD",    "Trivia, Sets &amp; Compound Links"),
        ("purple", "🟪 TIER 4 &bull; TRICKY WORDPLAY", "Lateral Wordplay &amp; Letter Shifts"),
    ]

    parts = [
        '                <!-- FULL-WIDTH DAILY WORD GUIDE -->',
        '                <details class="lexical-accordion" id="lexical-encyclopedia" open>',
        '                    <summary class="lexical-summary">',
        "                        <span>📖 TODAY'S WORD GUIDE: MEANINGS, ORIGINS &amp; HOW EACH GROUP CONNECTS</span>",
        '                        <span class="lexical-badge-pill">16 Words Explained &bull; Click to Open / Close &darr;</span>',
        '                    </summary>',
        '                    <div class="lexical-body">'
    ]

    for idx, cat in enumerate(categories):
        tier_color, tier_label, tier_sub = tier_styles[min(idx, len(tier_styles) - 1)]
        cat_title = cat.get("title", f"Tier {idx+1}")
        words = cat.get("words", [])
        words_joined = ", ".join(words)

        parts.append(f"""                        <!-- TIER {idx + 1} -->
                        <div class="lexical-tier-card" style="border-top: 5px solid var(--tier-{tier_color});">
                            <div class="lexical-tier-header">
                                <div class="lexical-tier-top">
                                    <span class="legend-chip chip-{tier_color}">{tier_label}</span>
                                    <span class="tier-type-badge">{tier_sub}</span>
                                </div>
                                <div class="tier-category-heading">{cat_title}</div>
                            </div>

                            <div class="wwwwwh-grid">
                                <div class="wwwwwh-box">
                                    <strong>GROUP CONNECTION:</strong> {words_joined} all share the unifying bond: <strong>{cat_title}</strong>.
                                </div>
                                <div class="wwwwwh-box">
                                    <strong>SOLVE STRATEGY:</strong> Verify all four words against <em>{cat_title}</em> before submitting to avoid 1-away traps with overlapping red herrings.
                                </div>
                            </div>

                            <div class="words-lexicon-grid">""")

        for word in words:
            wu = word.strip().upper()
            info = curated.get(wu, {})
            ipa = info.get("ipa", "").strip("[]/ ")
            ipa_html = f'<span class="lex-ipa">/{ipa}/</span>' if ipa else ''
            pos = info.get("pos", "")
            pos_html = f'<span class="lex-pos">{pos}</span>' if pos else ''
            definition = info.get("definition", f"Part of today's '{cat_title}' group.")
            etymology = info.get("etymology", "")
            sentence = info.get("sentence", "")

            etym_html = f'\n                                    <div class="lex-etym"><strong>Origin &amp; Note:</strong> {etymology}</div>' if etymology else ''
            sent_html = f'\n                                    <div class="lex-sentence">"{sentence.strip(chr(34) + chr(39))}"</div>' if sentence else ''

            parts.append(f"""                                <div class="lex-card">
                                    <div class="lex-header">
                                        <span class="lex-word">{wu}</span>
                                        {ipa_html}
                                        {pos_html}
                                    </div>
                                    <div class="lex-def">{definition}</div>{etym_html}{sent_html}
                                </div>""")

        parts.append("""                            </div>
                        </div>""")

    parts.append("                    </div>")
    parts.append("                </details>")

    return "\n".join(parts)


def update_lexical_accordion_in_html(html_content: str, puzzle_data: Dict[str, Any], root_dir: Path) -> str:
    """Replace the <details class="lexical-accordion" id="lexical-encyclopedia"> block inside html_content."""
    new_accordion = generate_lexical_accordion_html(puzzle_data, root_dir)
    pattern = re.compile(
        r'(?:<!-- FULL-WIDTH DAILY WORD GUIDE -->\s*)?<details class="lexical-accordion" id="lexical-encyclopedia"[^>]*>.*?</details>',
        re.DOTALL
    )
    if not pattern.search(html_content):
        return html_content
    return pattern.sub(new_accordion, html_content, count=1)


def sync_breakdowns_encyclopedia(root_dir: Path, puzzle_data: Dict[str, Any], dry_run: bool = False) -> bool:
    """Replace the <details class="lexical-accordion" id="lexical-encyclopedia"> block in public/breakdowns.html."""
    breakdowns_file = root_dir / "public" / "breakdowns.html"
    if not breakdowns_file.exists():
        return False

    orig_content = breakdowns_file.read_text(encoding="utf-8")
    new_accordion = generate_lexical_accordion_html(puzzle_data, root_dir)

    pattern = re.compile(
        r'(?:<!-- FULL-WIDTH DAILY WORD GUIDE -->\s*)?<details class="lexical-accordion" id="lexical-encyclopedia"[^>]*>.*?</details>',
        re.DOTALL
    )

    if not pattern.search(orig_content):
        print("    [!] Could not locate #lexical-encyclopedia block in breakdowns.html")
        return False

    updated_content = pattern.sub(new_accordion, orig_content, count=1)

    if updated_content != orig_content:
        if not dry_run:
            breakdowns_file.write_text(updated_content, encoding="utf-8")
            print("    [✓] Synced 16-word lexical encyclopedia accordion.")
        else:
            print("    [~] [DRY-RUN] Would update 16-word lexical encyclopedia accordion.")
        return True
    else:
        print("    [-] Lexical encyclopedia already up-to-date.")
        return False
