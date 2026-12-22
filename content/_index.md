---
title: ''
summary: ''
date: 2026-12-22
type: landing

sections:
  - block: resume-biography-3
    content:
      username: me
      text: ''
      button:
        text: Download CV
        url: uploads/iudice-cv.pdf
      headings:
        about: ''
        education: ''
        interests: ''
    design:
      name:
        size: md
      avatar:
        size: medium
        shape: circle
  # Pages with `featured: true` in content/publications/*/index.md
  - block: collection
    id: featured
    content:
      title: Selected publications
      count: 0
      filters:
        folders:
          - publications
        featured_only: true
    design:
      view: citation
  - block: collection
    id: recent
    content:
      title: Recent publications
      count: 5
      filters:
        folders:
          - publications
        exclude_featured: true
    design:
      view: citation
---
