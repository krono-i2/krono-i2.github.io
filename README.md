# krono-i2.github.io

Academic website of Ivan Iudice, built with [Hugo](https://gohugo.io) and the
[HugoBlox](https://github.com/HugoBlox/kit) academic CV template (MIT license).
Every push to `main` builds and deploys the site to GitHub Pages.

## Where things are

| What | File |
| :--- | :--- |
| Bio, links, education, experience, awards | `data/authors/me.yaml` |
| Photo | `assets/media/authors/me.jpg` |
| Public CV (no private data) | `static/uploads/iudice-cv.pdf` |
| Publications | `publications.bib` |
| Projects, teaching, service | `content/projects/_index.md`, `content/teaching.md`, `content/service.md` |
| Menu | `config/_default/menus.yaml` |
| Layout fixes on top of the theme | `assets/css/custom.css` |

## Adding publications

Add the entries to `publications.bib`, then either

- push: the *Import Publications From Bibtex* workflow opens a pull request
  with the new pages (Settings > Actions > General must allow GitHub Actions
  to create pull requests), or
- run it locally, in an environment with `pip install academic`:

      python scripts/import_publications.py

Existing pages are never modified. To regenerate one from the bib:

    python scripts/import_publications.py --overwrite Dar2026a

To show a paper on the homepage, set `featured: true` in its `index.md`.

## Local preview

    pnpm install
    hugo server
