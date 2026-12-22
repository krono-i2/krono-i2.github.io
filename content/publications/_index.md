---
title: Publications
type: landing

# Publication pages: no share buttons, no author card, no previous/next
cascade:
  share: false
  profile: false
  pager: false
  reading_time: false

# The pages are generated from publications.bib: see README.md
sections:
  - block: collection
    id: journals
    content:
      title: Journal papers
      count: 0
      filters:
        folders:
          - publications
        publication_type: article-journal
      archive:
        enable: false
    design:
      view: citation
  - block: collection
    id: conferences
    content:
      title: Conference papers
      count: 0
      filters:
        folders:
          - publications
        publication_type: paper-conference
      archive:
        enable: false
    design:
      view: citation
  - block: collection
    id: chapters
    content:
      title: Book chapters
      count: 0
      filters:
        folders:
          - publications
        publication_type: chapter
      archive:
        enable: false
    design:
      view: citation
---
