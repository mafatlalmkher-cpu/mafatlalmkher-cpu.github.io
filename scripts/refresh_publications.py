#!/usr/bin/env python3
"""Refresh the saved publication list and author figures from OpenAlex.

Run by .github/workflows/publications.yml once a night. It reads both addresses
first, checks both answers, and writes data/publications.json and
data/author.json only when both are good, so the page never carries a fresh
list beside stale figures. A bad night writes nothing, leaves yesterday's pair
in place and exits with a failing status, which marks the run red in the Actions
tab. The date of the last successful refresh stays in the "generated" field of
each file, and the page shows it. No email address is sent with the request.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

AUTHOR = "A5037090350"
ORCID = "0000-0001-5600-0040"
FIELDS = (
    "doi,title,cited_by_count,type,publication_year,primary_location,authorships"
)
WORKS = (
    "https://api.openalex.org/works"
    "?filter=author.orcid:%s&per-page=200&select=%s" % (ORCID, FIELDS)
)
AUTHOR_URL = "https://api.openalex.org/authors/%s" % AUTHOR
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TIMEOUT = 60
# A night that returns far fewer works than the file already holds is treated as
# a bad answer, not as papers that disappeared.
FLOOR = 0.8


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            if r.status != 200:
                print("HTTP %s for %s" % (r.status, url))
                return None
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, ValueError, TimeoutError) as e:
        print("could not read %s: %s" % (url, e))
        return None


def held(path, key):
    try:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            return json.load(f).get(key)
    except (OSError, ValueError):
        return None


def write(path, payload):
    full = os.path.join(ROOT, path)
    with open(full, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print("wrote %s" % path)


def check_works(answer):
    """Return the usable works, or None with a reason printed."""
    results = (answer or {}).get("results")
    if not isinstance(results, list):
        print("no works list in the answer")
        return None
    clean = [
        w
        for w in results
        if isinstance(w, dict) and isinstance(w.get("title"), str) and w["title"]
    ]
    before = held("data/publications.json", "results")
    floor = int(len(before) * FLOOR) if isinstance(before, list) else 0
    if len(clean) < max(5, floor):
        print(
            "only %d usable works (file holds %d)"
            % (len(clean), len(before) if isinstance(before, list) else 0)
        )
        return None
    return clean


def check_author(answer):
    """Return the author figures, or None with a reason printed."""
    cited = (answer or {}).get("cited_by_count")
    if not isinstance(cited, int):
        print("no citation count in the answer")
        return None
    stats = answer.get("summary_stats") or {}
    return {
        "cited_by_count": cited,
        "works_count": answer.get("works_count"),
        "summary_stats": {"h_index": stats.get("h_index")},
    }


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # Read both addresses, then judge both answers, before writing anything.
    clean = check_works(get(WORKS))
    figures = check_author(get(AUTHOR_URL))

    if clean is None or figures is None:
        last = held("data/publications.json", "generated") or "never"
        print(
            "bad answer from OpenAlex: nothing written, the pair from %s stays in"
            " place" % last
        )
        return 1

    write(
        "data/publications.json",
        {
            "_note": "Written by the nightly job from OpenAlex. Do not edit by"
            " hand. To add or hide a paper, edit overrides.json.",
            "generated": stamp,
            "source": "https://openalex.org",
            "results": clean,
        },
    )
    payload = {
        "_note": "Written by the nightly job from OpenAlex. Do not edit by hand.",
        "generated": stamp,
        "source": "https://openalex.org",
    }
    payload.update(figures)
    write("data/author.json", payload)
    print("refresh of %s complete" % stamp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
