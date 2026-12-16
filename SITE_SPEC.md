# Yao-Qi Zhang academic website

Yao-Qi Zhang’s English-language academic website is hosted on GitHub Pages.

## Site and sources

- The home page contains the author's profile and full publication list. It follows [Jon Barron’s template](https://github.com/jonbarron/jonbarron.github.io), with a black-and-white K₃,₃ graph beside the bio, original figures beside the papers, and pale-yellow highlighting.
- The homepage and CV link to the author’s GitHub profile. The talks page includes Berlin and Pollica, with the Pollica slides available locally.
- The bio and CV use the author’s supplied academic information. The homepage displays 张耀奇. The CV download in this copy uses the 16 October revision with the corrected PhD wording, research funding, and talks.
- The publication list draws on [INSPIRE author record 1981598](https://inspirehep.net/authors/1981598) and the original arXiv papers. Each illustration links to its exact arXiv version and PDF page. Source-asset paths are recorded in `papers.json`.
- The 16 publications are grouped by research topic. Ten papers are highlighted.

## Run locally

```sh
python3 -m http.server 8000 --bind 127.0.0.1
python3 check_site.py
```

After editing `papers.json`, run `python3 render_publications.py` to refresh the publication lists. In the local authoring copy, this also updates the figure review sheet.
