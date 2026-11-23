# Yao-Qi Zhang · Academic website

A static, English-language academic website. The profile, illustrated publication list, and highlighted rows follow [Jon Barron's academic website template](https://github.com/jonbarron/jonbarron.github.io). Each publication links to its original figure in a specific arXiv version.

## Preview and check

Open `index.html` directly, or serve the directory locally.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
python3 check_site.py
```

The source of the publication list is `papers.json`. Each record has a `topic` and a `highlighted` flag. After editing a record or its image in `figures/`, regenerate the lists with the Python standard library.

```sh
python3 render_publications.py
python3 check_site.py
```

The generated HTML is included in the site and does not need a build at deployment. The home page and `publications.html` both work with JavaScript disabled. The same publication anchors are used on both pages.

## GitHub Pages

[The public website](https://yao-qizhang.github.io/) is served from the root of the `main` branch. Each paper illustration links to its page in the original PDF. The local authoring copy also includes an optional figure review sheet in `tasks/`.

Bibliographic metadata comes from [INSPIRE author record 1981598](https://inspirehep.net/authors/1981598) and the linked papers. The bio and CV use the author's supplied materials. The public repository is [Yao-QiZhang/yao-qizhang.github.io](https://github.com/Yao-QiZhang/yao-qizhang.github.io).
