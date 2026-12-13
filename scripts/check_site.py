from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.title = False
        self.description = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.links.append(a[k])
        if tag == "title":
            self.title = True
        if tag == "meta" and a.get("name") == "description" and a.get("content"):
            self.description = True


pages = list(Path(".").glob("**/index.html"))
errors = []
count = 0
for p in pages:
    q = Page()
    q.feed(p.read_text())
    if not q.title or not q.description:
        errors.append(f"{p}: missing title or description")
    for link in q.links:
        u = urlsplit(link)
        if u.scheme or u.netloc:
            continue
        count += 1
        target = p.parent / unquote(u.path) if u.path else p
        if target.is_dir():
            target = target / "index.html"
        if not target.exists():
            errors.append(f"{p}: missing {link}")
        elif u.fragment and target.suffix == ".html":
            other = Page()
            other.feed(target.read_text())
            if u.fragment not in other.ids:
                errors.append(f"{p}: missing fragment {link}")
print(f"Checked {len(pages)} pages and {count} local references")
if errors:
    raise SystemExit("\n".join(errors))
