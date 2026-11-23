"""Render the static publication lists and the author's figure review from papers.json."""

import argparse
from html import escape
import json
from pathlib import Path
from textwrap import indent

ROOT = Path(__file__).resolve().parent
REVIEW_PAGE = "tasks/figure-review.html"
START = "<!-- papers:start -->"
END = "<!-- papers:end -->"
TOPICS = {
    "cosmology": "Cosmology",
    "abjm": "ABJM",
    "sym": "SYM correlator and f-graph",
    "worldsheet": "Worldsheet & color-kinematics",
}


def figure_source(paper):
    figure = paper["figure"]
    return f'https://arxiv.org/pdf/{paper["arxiv"]}{figure["version"]}#page={figure["page"]}'


def author_list(names):
    authors = []
    for name in names:
        tag = "strong" if name == "Yao-Qi Zhang" else "span"
        authors.append(f'<{tag} class="author">{escape(name)}</{tag}>')
    return ", ".join(authors)


def image_element(paper, prefix=""):
    figure = paper["figure"]
    return (
        f'<img src="{prefix}figures/{paper["arxiv"]}.png" width="{figure["width"]}" '
        f'height="{figure["height"]}" loading="lazy" alt="{escape(figure["alt"])}">'
    )


def publication(paper, heading):
    ident = paper["arxiv"]
    arxiv = f"https://arxiv.org/abs/{ident}"
    journal = "https://doi.org/" + paper["doi"] if paper["doi"] else None
    links = [f'<a href="{arxiv}">arXiv</a>']
    if journal:
        links.append(f'<a href="{escape(journal)}">DOI</a>')
    links.append(f'<a href="https://inspirehep.net/literature/{paper["inspire"]}">INSPIRE</a>')
    selected = paper["highlighted"]
    css = "paper highlighted" if selected else "paper"
    accessible = '<span class="sr-only">Highlighted paper. </span>' if selected else ""
    return f'''        <article id="{escape(paper["id"])}" class="{css}">
          <figure class="paper-media">
            <a href="{figure_source(paper)}">{image_element(paper)}</a>
          </figure>
          <div class="paper-info">
            <{heading} class="paper-title">{accessible}<a href="{escape(journal or arxiv)}">{escape(paper["title"])}</a></{heading}>
            <p class="paper-authors">{author_list(paper["authors"])}</p>
            <p class="paper-venue"><em>{escape(paper["venue"])}</em></p>
            <p class="inline-links paper-links">{" ".join(links)}</p>
            <p class="paper-summary">{escape(paper["summary"])}</p>
          </div>
        </article>'''


def grouped_publications(papers, heading_level):
    groups = {topic: [] for topic in TOPICS}
    for paper in papers:
        groups[paper["topic"]].append(paper)

    links = []
    sections = []
    heading = f"h{heading_level}"
    for topic, group in groups.items():
        if not group:
            continue
        anchor = f"topic-{topic}"
        name = escape(TOPICS[topic])
        links.append(f'<a href="#{anchor}">{name}</a>')
        entries = "\n".join(publication(paper, f"h{heading_level + 1}") for paper in group)
        sections.append(f'''        <section id="{anchor}" class="paper-topic" aria-labelledby="{anchor}-heading">
          <{heading} id="{anchor}-heading" class="topic-title">{name}</{heading}>
{indent(entries, "  ")}
        </section>''')
    navigation = f'        <nav class="topic-links" aria-label="Publication topics">{" ".join(links)}</nav>'
    return [navigation, *sections]


def review_row(number, total, paper, note):
    figure = paper["figure"]
    ident = paper["arxiv"]
    version = ident + figure["version"]
    label = escape(figure["label"])
    selected = paper["highlighted"]
    # A draft edit belongs to the figure and highlight choice the author saw.
    key = escape(f'{version}|{figure["page"]}|{figure["label"]}|{figure["asset"]}|{int(selected)}')
    highlight_badge = "<span>Highlight</span>" if selected else ""
    replacement = f'（原选 {escape(note["replaces"])}）' if "replaces" in note else ""
    return f'''        <article id="review-{escape(paper["id"])}" class="review-paper{" highlighted" if selected else ""}"
                 data-number="{number:02d}" data-arxiv="{ident}" data-short="{escape(paper["short_title"])}" data-label="{label}" data-candidate="{key}">
          <figure>
            <a href="../figures/{ident}.png" aria-label="放大第 {number} 篇的选图">{image_element(paper, "../")}</a>
          </figure>
          <div>
            <div class="review-meta"><span class="review-number">{number:02d} / {total}</span>{highlight_badge}<a href="https://arxiv.org/abs/{version}">arXiv:{version}</a></div>
            <h2 lang="en">{escape(paper["title"])}</h2>
            <p class="review-reason">{escape(note["reason"])}</p>
            <p class="review-reason"><a href="{figure_source(paper)}">查看原文 PDF 第 {figure["page"]} 页</a></p>
            <details class="provenance"><summary>TeX 与图源</summary>
              <p>{label}{replacement}</p>
              <p><a href="https://arxiv.org/src/{version}">arXiv 同版源包</a> · <code>{escape(figure["tex"])}</code> · <code>{escape(figure["asset"])}</code></p>
            </details>
            <fieldset class="review-fields" hidden>
              <legend class="sr-only">第 {number} 篇的裁定</legend>
              <label>选图 <select><option value="keep" selected>采用</option><option value="replace">换图</option><option value="pending">待裁定</option></select></label>
              <label><input type="checkbox"{" checked" if selected else ""}> 加入 highlight</label>
              <label>备注 <input type="text" placeholder="替换图号或意见（可选）"></label>
            </fieldset>
          </div>
        </article>'''


def render(check=False):
    papers = json.loads((ROOT / "papers.json").read_text(encoding="utf-8"))
    sections = {
        "index.html": grouped_publications(papers, 3),
        "publications.html": grouped_publications(papers, 2),
    }
    if (ROOT / REVIEW_PAGE).is_file():
        notes = json.loads((ROOT / "tasks/figure-notes.json").read_text(encoding="utf-8"))
        sections[REVIEW_PAGE] = [
            review_row(i, len(papers), paper, notes[paper["arxiv"]])
            for i, paper in enumerate(papers, 1)
        ]
    stale = []
    for file, entries in sections.items():
        path = ROOT / file
        original = path.read_text(encoding="utf-8")
        if original.count(START) != 1 or original.count(END) != 1:
            raise ValueError(f"Missing or ambiguous publication markers in {file}")
        before, remainder = original.split(START)
        _, after = remainder.split(END)
        rendered = before + START + "\n" + "\n".join(entries) + "\n" + END + after
        if rendered != original:
            if check:
                stale.append(file)
            else:
                path.write_text(rendered, encoding="utf-8")
    return stale


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check that generated HTML is current")
    outdated = render(check=parser.parse_args().check)
    if outdated:
        raise SystemExit("Run python3 render_publications.py to update " + ", ".join(outdated))
