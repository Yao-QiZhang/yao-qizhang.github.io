"""Check local links and anchors, paper images, and generated static pages."""

from html.parser import HTMLParser
import json
from pathlib import Path
import struct
import sys
from urllib.parse import unquote, urlsplit

from render_publications import REVIEW_PAGE, ROOT, render

PAGES = (
    "index.html", "research.html", "publications.html", "cv.html", "talks.html",
    "interests.html",
)
if (ROOT / REVIEW_PAGE).is_file():
    PAGES += (REVIEW_PAGE,)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.h1_count = 0
        self.main_count = 0
        self.errors = []

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        identifier = fields.get("id")
        if identifier:
            if identifier in self.ids:
                self.errors.append(f"duplicate id: {identifier}")
            self.ids.add(identifier)
        if tag == "h1":
            self.h1_count += 1
        if tag == "main":
            self.main_count += 1
        if tag == "img" and not fields.get("alt"):
            self.errors.append(f"missing alt text: {fields.get('src')}")
        for key in ("href", "src"):
            if key in fields:
                self.links.append(fields[key])


def main():
    errors = []
    pages = {}
    for name in PAGES:
        path = ROOT / name
        if not path.is_file():
            errors.append(f"missing page: {name}")
            continue
        parsed = Page()
        parsed.feed(path.read_text(encoding="utf-8"))
        if parsed.main_count != 1 or parsed.h1_count != 1:
            parsed.errors.append("expected one main and one h1")
        errors.extend(f"{name}: {message}" for message in parsed.errors)
        pages[path] = parsed

    for path, parsed in pages.items():
        for link in parsed.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"{path.name}: missing local target {link}")
            elif target in pages and url.fragment and unquote(url.fragment) not in pages[target].ids:
                errors.append(f"{path.name}: unknown fragment {link}")

    papers = json.loads((ROOT / "papers.json").read_text(encoding="utf-8"))
    identifiers = [paper["arxiv"] for paper in papers]
    if identifiers != sorted(set(identifiers), reverse=True):
        errors.append("paper IDs must be unique and ordered by first arXiv posting")
    for paper in papers:
        ident, figure = paper["arxiv"], paper["figure"]
        if not isinstance(paper.get("highlighted"), bool):
            errors.append(f"{ident}: highlighted must be true or false")
        if paper["authors"].count("Yao-Qi Zhang") != 1 or not all(figure.values()):
            errors.append(f"{ident}: incomplete paper or figure attribution")
        image_path = ROOT / "figures" / f"{ident}.png"
        if image_path.is_file():
            with image_path.open("rb") as file:
                header = file.read(24)
            if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", header[16:]) != (figure["width"], figure["height"]):
                errors.append(f"{ident}: image format or dimensions disagree with papers.json")
        else:
            errors.append(f"{ident}: missing figure")
    for stale in render(check=True):
        errors.append(f"{stale}: generated content is stale; run python3 render_publications.py")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    highlighted = sum(paper["highlighted"] for paper in papers)
    print(f"PASS: {len(pages)} pages, {len(papers)} illustrated papers, {highlighted} highlights")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
