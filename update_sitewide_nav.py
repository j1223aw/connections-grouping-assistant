import re
from pathlib import Path

PAGES = [
    Path('public/breakdowns.html'),
    Path('public/strategy.html'),
    Path('public/faq.html'),
    Path('public/nyt-connections-guide.html'),
    Path('public/about.html'),
    Path('public/contact.html'),
    Path('public/privacy.html'),
    Path('public/terms.html'),
    Path('public/scratchboard.html'),
]

DISCLAIMER_TEXT = '<p style="font-size: 11px; opacity: 0.8; margin: 4px auto 12px; max-width: 600px;">Connections Grouping Assistant is an independent educational companion and is not affiliated with, sponsored by, or endorsed by The New York Times Company.</p>'

def update_page(p: Path):
    if not p.exists():
        return
    txt = p.read_text(encoding='utf-8')

    # Update header nav links if present
    # Standardize nav-links
    if '<div class="nav-links">' in txt:
        # replace existing nav-links block
        def nav_replacer(match):
            links = match.group(0)
            if 'scratchboard.html' not in links:
                # add scratchboard
                links = links.replace('<a href="breakdowns.html">', '<a href="scratchboard.html">Scratchboard</a>\n                    <a href="breakdowns.html">')
            # ensure Daily Hints is linked properly
            if '<a href="index.html">Daily Hints</a>' not in links and '<a href="index.html" class="active"' not in links:
                links = re.sub(r'<a href="index\.html">.*?</a>', '<a href="index.html">Daily Hints</a>', links)
            return links

        txt = re.sub(r'<div class="nav-links">.*?</div>', nav_replacer, txt, flags=re.DOTALL)

    # Standardize footer disclaimer
    if 'independent educational companion and is not affiliated' not in txt:
        txt = txt.replace(
            '<p>&copy; 2026 Connections Grouping Assistant. Independent Puzzle Companion.</p>',
            f'<p>&copy; 2026 Connections Grouping Assistant. Independent Puzzle Companion.</p>\n            {DISCLAIMER_TEXT}'
        )
        txt = txt.replace(
            '<p>&copy; 2026 Connections Grouping Assistant. All rights reserved.</p>',
            f'<p>&copy; 2026 Connections Grouping Assistant. All rights reserved.</p>\n            {DISCLAIMER_TEXT}'
        )

    # Standardize footer links
    if 'scratchboard.html' not in txt and '<div class="footer-links">' in txt:
        txt = txt.replace(
            '<div class="footer-links">\n                <a href="index.html">',
            '<div class="footer-links">\n                <a href="index.html">Daily Hints</a>\n                <a href="scratchboard.html">Scratchboard</a>\n                <a href="'
        )
        txt = txt.replace(
            '<div class="footer-links">\n                <a href="breakdowns.html">',
            '<div class="footer-links">\n                <a href="index.html">Daily Hints</a>\n                <a href="scratchboard.html">Scratchboard</a>\n                <a href="breakdowns.html">'
        )

    p.write_text(txt, encoding='utf-8')
    print(f"Updated {p.name}")

if __name__ == '__main__':
    for page in PAGES:
        update_page(page)
