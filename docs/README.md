# ePaper Project Docs

Documentation for the ePaper project, written as a build log. Each post is
published to the website, Substack, LinkedIn and GitHub. Everything is public
domain (Unlicense): free to use, at your own risk.

## Layout

```
docs/
├── posts/                  # The build-log series, one folder per post
│   └── 001-slug/
│       ├── index.md        # Main post (source of truth for every platform)
│       ├── linkedin.md     # Short LinkedIn version
│       └── images/         # Images used only by this post
├── hardware/               # English hardware reference: pin map, schematic, layout
├── changes/                # One short doc per change: what, why, how it was tested
├── notes/                  # Rough notes, photos, measurements: not for publishing
├── assets/                 # Images and files shared across several posts
└── templates/post/         # Copy this folder to start a new post
```

## Writing a new post

1. Copy `templates/post/` to `posts/NNN-short-slug/` (next number, lowercase, hyphens).
2. Fill in the front matter in `index.md` and keep `status: draft` while writing.
3. Put the post's images in its `images/` folder and link them with relative paths.
4. When it's done, set `status: ready`. After publishing, set `status: published`
   and fill in the URLs under `published:`.

## Style: visual first

Less text, more pictures. Every section opens with a diagram, chart, photo or
table, followed by a few short lines. Aim for under 500 words per post.
Export diagrams to PNG/SVG for publishing and keep their source files next to
them in `images/`. Full rules are in `CLAUDE.md`.

## Publishing

| Platform | What to use |
|----------|-------------|
| Website  | `index.md` as is. Front matter works with most static site generators (Hugo, Jekyll, Astro). |
| Substack | Paste the rendered `index.md` and upload the images. Set the canonical URL to the website post. |
| LinkedIn | `linkedin.md` as a post, or `index.md` as a LinkedIn article, linking to the website. |
| GitHub   | Already published: the repo renders `docs/posts/*/index.md` directly. |

## Posts

| # | Title | Status |
|---|-------|--------|
| _none yet_ | | |
