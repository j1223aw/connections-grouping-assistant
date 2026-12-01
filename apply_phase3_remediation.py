"""
apply_phase3_remediation.py

Surgically injects Canonical links, Open Graph / Twitter tags, and rich JSON-LD
schema into all core public/*.html pages to satisfy CHK-001 through CHK-007.
"""

from pathlib import Path
import re

PUBLIC_DIR = Path("public")

PAGE_METADATA = {
    "index.html": {
        "canonical": "https://connectionsassistant.com/",
        "title": "Connections Grouping Assistant | Word Puzzle Strategy & Solver",
        "desc": "Free NYT Connections puzzle companion and scratchboard. Test candidate word groups, explore category connections, and avoid decoy traps.",
        "type": "website",
    },
    "breakdowns.html": {
        "canonical": "https://connectionsassistant.com/breakdowns.html",
        "title": "Daily Video Walkthroughs & Board Breakdowns | Connections Assistant",
        "desc": "Daily NYT Connections video walkthroughs and lateral trap breakdowns. Master board solutions, analyze polysemic words, and avoid decoy groupings.",
        "type": "website",
    },
    "strategy.html": {
        "canonical": "https://connectionsassistant.com/strategy.html",
        "title": "Master Strategy Guide & Cognitive Practice | Connections Assistant",
        "desc": "Advanced NYT Connections strategy guide. Master lateral deduction, eliminate 5-word polysemic traps, and test pattern recognition with interactive cognitive drills.",
        "type": "article",
    },
    "faq.html": {
        "canonical": "https://connectionsassistant.com/faq.html",
        "title": "Frequently Asked Questions & Methodology | Connections Assistant",
        "desc": "Frequently asked questions about the Connections Grouping Assistant. Discover our semantic analysis methodology, spoiler-shield hints, and anti-cheat design.",
        "type": "website",
    },
    "nyt-connections-guide.html": {
        "canonical": "https://connectionsassistant.com/nyt-connections-guide.html",
        "title": "NYT Connections Rules, Strategy & How to Play | Connections Assistant",
        "desc": "The ultimate beginner-to-advanced guide on how to play NYT Connections. Master color tiers, identify tricky wordplay, and avoid common traps.",
        "type": "article",
    },
    "about.html": {
        "canonical": "https://connectionsassistant.com/about.html",
        "title": "About Us & Mission | Connections Grouping Assistant",
        "desc": "Learn about the mission behind Connections Grouping Assistant: providing zero-spoiler cognitive practice to help daily word puzzle players protect their streaks.",
        "type": "website",
    },
    "contact.html": {
        "canonical": "https://connectionsassistant.com/contact.html",
        "title": "Contact Us | Connections Grouping Assistant",
        "desc": "Contact the Connections Grouping Assistant team for bug reports, feedback, and puzzle suggestions.",
        "type": "website",
    },
    "privacy.html": {
        "canonical": "https://connectionsassistant.com/privacy.html",
        "title": "Privacy Policy | Connections Grouping Assistant",
        "desc": "Privacy policy for the Connections Grouping Assistant web application.",
        "type": "website",
    },
    "terms.html": {
        "canonical": "https://connectionsassistant.com/terms.html",
        "title": "Terms of Service | Connections Grouping Assistant",
        "desc": "Terms of service and acceptable use policy for Connections Grouping Assistant.",
        "type": "website",
    },
}

SCHEMA_MAP = {
    "index.html": """
    <!-- Structured Data (JSON-LD): WebApplication -->
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "WebApplication",
      "name": "Connections Grouping Assistant",
      "url": "https://connectionsassistant.com/",
      "applicationCategory": "GameApplication",
      "operatingSystem": "All",
      "description": "Free NYT Connections puzzle companion and scratchboard. Test candidate word groups, explore category connections, and avoid decoy traps.",
      "offers": {
        "@type": "Offer",
        "price": "0",
        "priceCurrency": "USD"
      }
    }
    </script>
""",
    "strategy.html": """
    <!-- Structured Data (JSON-LD): TechArticle -->
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "TechArticle",
      "headline": "Master Strategy Guide & Cognitive Practice | Connections Assistant",
      "description": "Advanced NYT Connections strategy guide. Master lateral deduction, eliminate 5-word polysemic traps, and test pattern recognition with interactive cognitive drills.",
      "url": "https://connectionsassistant.com/strategy.html",
      "author": {
        "@type": "Organization",
        "name": "Connections Assistant",
        "url": "https://connectionsassistant.com/"
      },
      "publisher": {
        "@type": "Organization",
        "name": "Connections Assistant",
        "url": "https://connectionsassistant.com/"
      }
    }
    </script>
""",
    "faq.html": """
    <!-- Structured Data (JSON-LD): FAQPage -->
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "FAQPage",
      "mainEntity": [
        {
          "@type": "Question",
          "name": "How does this helper organize the 16 words?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "The assistant provides an interactive zero-spoiler scratchboard where you can test 4-word candidate combinations, explore lexical meanings, and avoid burning your 4 daily guesses."
          }
        },
        {
          "@type": "Question",
          "name": "What is the 'Spoiler Shield' and how does it protect your fun?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "Our spoiler shield ensures you can analyze candidate groupings, get gentle nudges, and check for decoy traps without ever revealing the final solution categories until you choose to unlock them."
          }
        },
        {
          "@type": "Question",
          "name": "What is a 'Red Herring' and how do you warn about them?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "A red herring or decoy trap occurs when 5 or more words seem to belong to the same category. We highlight these overlapping traps so you don't burn lives on false themes."
          }
        },
        {
          "@type": "Question",
          "name": "Is using this helper considered cheating?",
          "acceptedAnswer": {
            "@type": "Answer",
            "text": "No. It is an educational scratchboard and strategy training tool designed to practice grouping logic and preserve cognitive sharpness without giving away direct answers."
          }
        }
      ]
    }
    </script>
""",
    "about.html": """
    <!-- Structured Data (JSON-LD): AboutPage & Organization -->
    <script type="application/ld+json">
    {
      "@context": "https://schema.org",
      "@type": "AboutPage",
      "name": "About Connections Grouping Assistant",
      "url": "https://connectionsassistant.com/about.html",
      "description": "About Connections Grouping Assistant: our mission, zero-spoiler methodology, and how we help daily word puzzle players protect their streaks.",
      "publisher": {
        "@type": "Organization",
        "name": "Connections Assistant",
        "url": "https://connectionsassistant.com/"
      }
    }
    </script>
"""
}

def apply_fixes():
    for page_name, meta in PAGE_METADATA.items():
        file_path = PUBLIC_DIR / page_name
        if not file_path.exists():
            print(f"Skipping missing file: {page_name}")
            continue

        content = file_path.read_text(encoding="utf-8")
        
        # 1. Inject canonical link if not present
        if '<link rel="canonical"' not in content:
            canon_tag = f'\n    <link rel="canonical" href="{meta["canonical"]}">\n'
            content = content.replace("</head>", f"{canon_tag}</head>", 1)

        # 2. Inject Open Graph / Twitter tags if not present
        if 'property="og:title"' not in content:
            og_block = f"""
    <!-- Open Graph / Social Media Card Meta -->
    <meta property="og:type" content="{meta['type']}">
    <meta property="og:title" content="{meta['title']}">
    <meta property="og:description" content="{meta['desc']}">
    <meta property="og:url" content="{meta['canonical']}">
    <meta property="og:image" content="https://connectionsassistant.com/todays_family_board.png">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{meta['title']}">
    <meta name="twitter:description" content="{meta['desc']}">
    <meta name="twitter:image" content="https://connectionsassistant.com/todays_family_board.png">
"""
            content = content.replace("</head>", f"{og_block}</head>", 1)

        # 3. Inject Schema if applicable and not present
        if page_name in SCHEMA_MAP and '<script type="application/ld+json">' not in content:
            content = content.replace("</head>", f"{SCHEMA_MAP[page_name]}\n</head>", 1)

        file_path.write_text(content, encoding="utf-8")
        print(f"[✓] Remediated: {page_name}")

if __name__ == "__main__":
    apply_fixes()
