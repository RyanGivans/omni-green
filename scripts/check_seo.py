from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json, xml.etree.ElementTree as ET

BASE = "https://omnigreennwa.com/"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.meta = {}
        self.canonical = []
        self.graph = []
        self.ld = False
        self.h1 = 0
        self.images = []
        self.ids = set()
        self.links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "meta":
            self.meta.setdefault(a.get("name") or a.get("property"), []).append(
                a.get("content", "")
            )
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag == "script" and a.get("type") == "application/ld+json":
            self.ld = True
        if tag == "img":
            self.images.append(a)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a" and a.get("href"):
            self.links.append(a["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script":
            self.ld = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.ld:
            self.graph.append(json.loads(data))


pages = sorted(p for p in Path(".").glob("**/index.html") if p.parts[0] != "review-v5")
errors = []
warnings = []
titles = set()
descriptions = set()
expected = set()
for p in pages:
    q = Page()
    q.feed(p.read_text())
    url = BASE + p.as_posix().removesuffix("index.html")
    expected.add(url)

    def check(ok, msg):
        if not ok:
            errors.append(f"{p}: {msg}")

    check(q.canonical == [url], "canonical URL missing, duplicated or incorrect")
    check(q.meta.get("og:url") == [url], "Open Graph URL incorrect")
    check(bool(q.title.strip()) and q.title not in titles, "missing or duplicate title")
    titles.add(q.title)
    desc = q.meta.get("description", [])
    check(
        len(desc) == 1 and bool(desc[0]) and desc[0] not in descriptions,
        "missing or duplicate description",
    )
    descriptions.update(desc)
    check(bool(q.graph), "missing structured data")
    for a in q.images:
        check("alt" in a, "image without alt attribute: " + a.get("src", ""))
    for key in ["og:image", "twitter:image"]:
        for value in q.meta.get(key, []):
            u = urlsplit(value)
            check(
                value.startswith(BASE) and Path(unquote(u.path.lstrip("/"))).is_file(),
                f"{key} is not a valid production asset",
            )
    if q.h1 != 1:
        warnings.append(f"{p}: {q.h1} H1 headings")
    if p.parts[0] == "interiors":
        check(
            not any("14796856023" in a for a in q.links),
            "exterior phone link on interior page",
        )
    if len(q.title) > 75:
        warnings.append(f"{p}: long search title ({len(q.title)} characters)")
root = ET.parse("sitemap.xml").getroot()
actual = [
    x.text
    for x in root.findall(
        "{http://www.sitemaps.org/schemas/sitemap/0.9}url/{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    )
]
if set(actual) != expected or len(actual) != len(expected):
    errors.append("Sitemap does not match all canonical production pages")
print(f"SEO checks: {len(pages)} pages; {len(actual)} sitemap URLs")
for w in warnings:
    print("Review:", w)
if errors:
    raise SystemExit("\n".join(errors))
