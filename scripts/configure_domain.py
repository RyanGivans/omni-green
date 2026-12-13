"""Run after the official domain is approved: python scripts/configure_domain.py https://example.com/"""

from pathlib import Path
import re, sys
from urllib.parse import urlsplit

if (
    len(sys.argv) != 2
    or urlsplit(sys.argv[1]).scheme != "https"
    or not urlsplit(sys.argv[1]).netloc
):
    raise SystemExit("Supply the approved HTTPS website base URL.")
base = sys.argv[1].rstrip("/") + "/"
old = "https://ryangivans.github.io/omni-green/"
pages = sorted(p for p in Path(".").glob("**/index.html") if p.parts[0] != "review-v5")
for p in pages:
    url = base + p.as_posix().removesuffix("index.html")
    s = p.read_text().replace(old, base)
    s = re.sub(r'<link rel="canonical"[^>]*>', '', s)
    s = s.replace("</head>", f'<link rel="canonical" href="{url}"></head>')
    p.write_text(s)
Path("sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(
        f'  <url><loc>{base+p.as_posix().removesuffix("index.html")}</loc></url>'
        for p in pages
    )
    + "\n</urlset>\n"
)
Path("robots.txt").write_text(
    "User-agent: *\nAllow: /\nSitemap: " + base + "sitemap.xml\n"
)
