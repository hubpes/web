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

start = "<!-- AUTO-INDEX:START -->"
end = "<!-- AUTO-INDEX:END -->"
def metadata(p):
    m = Metadata()
    m.feed(p.read_text(encoding="utf-8", errors="replace"))
    return m
def visible(p):
    return not any(x.startswith(".") or x in ("scripts", "assets", "images", "immagini", "documenti") for x in p.relative_to(root).parts)
def page(p):
    return p.is_file() and p.suffix.lower() in (".html", ".htm") and p.name.lower() != "index.html" and 'name="portal-redirect"' not in p.read_text(encoding="utf-8", errors="replace")
template = (root / "scripts" / "public_index_template.html").read_text(encoding="utf-8")
def generate(directory):
    if directory == root: return
    target = directory / "index.html"
    if not target.exists():
        source = template.replace("<title>Hubpes · Mein Web-Portal</title>", "<title>" + html.escape(directory.name) + " · Hubpes</title>").replace("Alles Wichtige. An einem Ort.", html.escape(directory.name)).replace('<section class="hero">', '<p><a class="button" href="../">← Zurück</a></p><section class="hero">')
        before, rest = source.split(start, 1)
        _, after = rest.split(end, 1)
        source = before + start + "\n" + end + after
    else:
        source = target.read_text(encoding="utf-8")
    if start not in source or end not in source: return
    before, rest = source.split(start, 1)
    old, after = rest.split(end, 1)
    cards = []
    for p in sorted(directory.iterdir(), key=lambda p: p.name.casefold()):
        if not visible(p): continue
        if p.is_dir() and (p / "index.html").is_file():
            href = quote(p.name) + "/"
            m = metadata(p / "index.html")
        elif page(p):
            href = quote(p.name)
            m = metadata(p)
        else: continue
        existing = next((c for c in re.findall(r'<article class="card">.*?</article>', old, re.S) if 'href="' + html.escape(href, quote=True) + '"' in c), None)
        if existing:
            cards.append(existing)
            continue
        title = html.escape(m.title.strip() or p.stem.replace("_", " ").replace("-", " "))
        desc = html.escape(m.description.strip() or "Diese Seite im Web-Portal öffnen.")
        cards.append(f'<article class="card"><div class="icon" aria-hidden="true">📁</div><div class="tag">Web-Portal</div><h2>{title}</h2><p>{desc}</p><a class="button" href="{href}">Öffnen ↗</a></article>')
    target.write_text(before + start + "\n" + "\n".join(cards) + ("\n" if cards else "") + end + after, encoding="utf-8")
directories = {root}
for p in root.rglob("*"):
    if visible(p) and p.is_file() and p.suffix.lower() in (".html", ".htm"):
        d = p.parent
        while d != root:
            directories.add(d)
            d = d.parent
for d in sorted(directories, key=lambda p: len(p.parts), reverse=True):
    generate(d)
