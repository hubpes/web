import pathlib, re, html
from html.parser import HTMLParser
from urllib.parse import quote

root = pathlib.Path(__file__).resolve().parents[1]
index = root / "index.html"
class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.title = ""
        self.description = ""
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title": self.in_title = True
        if tag == "meta" and attrs.get("name", "").lower() == "description":
            self.description = attrs.get("content", "")
    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title += data

source = index.read_text(encoding="utf-8")
start = "<!-- AUTO-INDEX:START -->"
end = "<!-- AUTO-INDEX:END -->"
before, rest = source.split(start, 1)
old, after = rest.split(end, 1)
cards = []
for p in sorted(root.iterdir(), key=lambda p: p.name.casefold()):
    if not p.is_file() or p.suffix.lower() not in (".html", ".htm") or p.name.lower() == "index.html": continue
    href = quote(p.name)
    existing = next((c for c in re.findall(r'<article class="card">.*?</article>', old, re.S) if 'href="' + html.escape(href, quote=True) + '"' in c), None)
    if existing:
        cards.append(existing)
        continue
    m = Metadata()
    m.feed(p.read_text(encoding="utf-8", errors="replace"))
    title = html.escape(m.title.strip() or p.stem.replace("_", " ").replace("-", " "))
    desc = html.escape(m.description.strip() or "Diese Seite im Web-Portal öffnen.")
    cards.append(f'<article class="card"><div class="icon" aria-hidden="true">📄</div><div class="tag">Web-Portal</div><h2>{title}</h2><p>{desc}</p><a class="button" href="{href}">Seite öffnen ↗</a></article>')
index.write_text(before + start + "\n" + "\n".join(cards) + "\n" + end + after, encoding="utf-8")
