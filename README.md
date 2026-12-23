# Web CV of Mafatlal M. Kher

One page, four files to edit. Nothing here needs a build step: GitHub Pages
serves the folder as it stands, so an edit on github.com is live within a minute.

## Where each thing is edited

| What you want to change | File | How |
| --- | --- | --- |
| Positions, education, editorial roles, awards, talks and posters, the publication lists, your part in each paper, the news lines | `data/content.js` | Each list is a named block. Copy an existing line, change its text, keep the commas and brackets. |
| A paper OpenAlex has not indexed yet, or a record that is not yours | `data/overrides.json` | `add` puts a paper on the page, `hide` keeps one off. Shapes are below. |
| Section prose: research goals, teaching, what you offer, the headings, contact details | `index.html` | The text sits in plain HTML between the tags. |
| Figures | `figures/` | Replace a file, keeping its name. Export at 600 DPI and save as WebP or JPEG. |
| Citation counts, h-index, works count | nothing | The nightly job writes them. |

Do not edit `data/publications.json` or `data/author.json`. The nightly job
overwrites both.

## How the publication list stays current

1. The page loads `data/publications.json`, saved by the job the night before.
2. If that file is missing, empty or malformed, the page reads OpenAlex itself,
   so a fresh copy of this repo still shows the full list.
3. `data/overrides.json` is applied last: `hide` removes records, `add` puts
   your own entries at the top.
4. Repeats are merged. Two records of one paper, such as a preprint and the
   published article, or two OpenAlex entries, are matched by DOI first and by
   title second. The published version wins over the preprint, and between two
   of the same kind the one with more citations wins.

The job is `.github/workflows/publications.yml`, which runs
`scripts/refresh_publications.py` at 03:17 UTC and commits only when something
changed. It writes nothing when OpenAlex is down or returns a short answer, so a
bad night leaves the previous file in place. No email address is sent with the
request. To run it by hand: the repository's Actions tab, Refresh publications,
Run workflow.

OpenAlex is read through your ORCID, 0000-0001-5600-0040, so a new paper appears
once the publisher has sent that ORCID to Crossref. That usually takes a few days
to a few weeks. Until then, add the paper in `data/overrides.json` and delete
that entry once it appears on its own.

## Shapes for `data/overrides.json`

```json
{
  "add": [
    {
      "title": "Title of the paper, without a full stop",
      "authors": "First Author, Mafatlal M. Kher, Last Author",
      "year": 2027,
      "journal": "Plant Disease",
      "doi": "10.1234/example",
      "type": "article"
    }
  ],
  "hide": ["10.1234/not-my-paper", { "title": "A paper by my namesake" }]
}
```

Only `title` is required in an `add` entry. A DOI in `hide` is written bare, with
no `https://doi.org/` in front. Both lists may be empty: `"add": []`.

## Switching to another source later

The page calls one address for the live read and the job calls the same one. To
move from OpenAlex to Crossref or to the ORCID API, change the URL and the three
field names (`title`, `cited_by_count`, `publication_year`) in
`scripts/refresh_publications.py`, and the matching line in `index.html`. The
saved file keeps its shape, so the page needs no other change.

## Going live

1. Create a public repository named `<username>.github.io`.
2. Settings, Pages, under "Build and deployment", under "Source", select
   GitHub Actions. Do not choose "Deploy from a branch". The nightly job
   commits with the workflow's default token, and GitHub starts no
   branch-based Pages build for such a commit, so on that setting the site
   would stop updating.
3. Upload this folder. The address is `https://<username>.github.io/`.

The workflow asks for write access itself, in its own `permissions` block, so
it should be able to commit whatever the repository's default is. If the
nightly job ever fails at its commit step with a permissions error, the
fallback is Settings, Actions, General, Workflow permissions, Read and write.

## What is in the folder

```
index.html                 the page: prose, layout, the reading logic
data/content.js            every list on the page
data/overrides.json        papers added by hand, records kept off
data/publications.json     saved nightly, not edited by hand
data/author.json           saved nightly, not edited by hand
figures/                   figures 1 to 8, and the course card pictures
fonts/                     the two typefaces, so nothing loads from Google
scripts/                   the nightly refresh script
.github/workflows/         the nightly job
```
