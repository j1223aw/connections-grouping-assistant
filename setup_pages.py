import re

def create_scratchboard():
    with open('public/index.html', 'r', encoding='utf-8') as f:
        content = f.read()

    # Title
    content = re.sub(
        r'<title>.*?</title>',
        '<title>NYT Connections Scratchboard & Interactive Solver | Connections Grouping Assistant</title>',
        content
    )

    # Description
    content = re.sub(
        r'<meta\s+name=["\']description["\']\s+content=["\'].*?["\']>',
        '<meta name="description" content="Free interactive NYT Connections scratchboard and practice grid. Test candidate groups, shuffle tiles, and find gentle hints with zero spoilers.">',
        content
    )

    # Canonical
    content = re.sub(
        r'<link\s+rel=["\']canonical["\']\s+href=["\'].*?["\']>',
        '<link rel="canonical" href="https://connectionsassistant.com/scratchboard.html">',
        content
    )

    # Nav links
    old_nav = '''<div class="nav-links">
                    <a href="breakdowns.html">Breakdowns</a>'''
    new_nav = '''<div class="nav-links">
                    <a href="index.html">Daily Hints</a>
                    <a href="scratchboard.html" class="active" style="font-weight: 700; color: #2d3436;">Scratchboard</a>
                    <a href="breakdowns.html">Breakdowns</a>'''
    content = content.replace(old_nav, new_nav)

    # Announcement Banner pointing to index.html
    content = content.replace('href="breakdowns.html#today"', 'href="index.html"')
    content = re.sub(r'Watch\s+\w+\'s breakdown\s*&rarr;', "Read Today's Zero-Spoiler Hints &amp; Breakdown &rarr;", content)

    # Footer update
    footer_old = '''<footer>
            <p>&copy; 2026 Connections Grouping Assistant. Independent Puzzle Companion.</p>
            <div class="footer-links">'''
    footer_new = '''<footer>
            <p>&copy; 2026 Connections Grouping Assistant. Independent Puzzle Companion.</p>
            <p style="font-size: 11px; opacity: 0.8; margin: 4px auto 12px; max-width: 600px;">Connections Grouping Assistant is an independent educational companion and is not affiliated with, sponsored by, or endorsed by The New York Times Company.</p>
            <div class="footer-links">
                <a href="index.html">Daily Hints</a>
                <a href="scratchboard.html">Scratchboard</a>'''
    content = content.replace(footer_old, footer_new)

    with open('public/scratchboard.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Created public/scratchboard.html successfully. Size:", len(content))

if __name__ == '__main__':
    create_scratchboard()
