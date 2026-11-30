#!/usr/bin/env python3
"""Fetch primary bibliographic records showing that PROBLEM_ID is resolved.

Stdlib only. Run from this folder: python3 fetch_evidence.py
Writes evidence.json next to this script.
"""
import datetime
import html
import json
import re
import time
import urllib.request

PROBLEM_ID = "MATH-10022"
CLAIM = "The Williamson conjecture (Williamson matrices exist for every order) is false: Dokovic (Discrete Math. 115, 1993) found none of order 35; Holzmann, Kharaghani and Tayfeh-Rezaie (Des. Codes Cryptogr. 46, 2008) enumerated all odd orders up to 59 and found none for 35, 47, 53, 59."
SOURCES = [
    [
        "crossref",
        "10.1016/0012-365x(93)90495-f",
        "resolving paper: Dokovic 1993 (orders 33, 35, 39)"
    ],
    [
        "crossref",
        "10.1007/s10623-007-9163-5",
        "confirming exhaustive enumeration: odd orders up to 59"
    ],
    [
        "publisher_page",
        "https://link.springer.com/article/10.1007/s10623-007-9163-5",
        "abstract of the 2008 paper (states none exist for n = 35, 47, 53, 59)"
    ]
]

UA = {"User-Agent": "unsolved-science-status-audit/1.0 (stdlib urllib)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def metas(page, name):
    pat = r'<meta\s+(?:name|property)="' + re.escape(name) + r'"\s+content="(.*?)"'
    return [html.unescape(x).strip() for x in re.findall(pat, page, re.S)]


def arxiv(arxiv_id):
    url = "https://export.arxiv.org/abs/" + arxiv_id
    page = get(url)
    comments = re.search(r'class="tablecell comments[^"]*">(.*?)</td>', page, re.S)
    return {
        "kind": "arxiv",
        "url": url,
        "arxiv_id": arxiv_id,
        "title": (metas(page, "citation_title") or [None])[0],
        "authors": metas(page, "citation_author"),
        "first_submitted": (metas(page, "citation_date") or [None])[0],
        "latest_version_date": (metas(page, "citation_online_date") or [None])[0],
        "doi_listed_on_arxiv": (metas(page, "citation_doi") or [None])[0],
        "comments": re.sub(r"<.*?>", "", comments.group(1)).strip() if comments else None,
        "abstract": (metas(page, "og:description") or [None])[0],
    }


def crossref(doi):
    url = "https://api.crossref.org/works/" + doi
    m = json.loads(get(url))["message"]
    parts = (m.get("issued") or {}).get("date-parts") or [[None]]
    return {
        "kind": "crossref",
        "url": url,
        "doi": m.get("DOI"),
        "title": (m.get("title") or [None])[0],
        "authors": [" ".join(x for x in (a.get("given"), a.get("family")) if x) for a in m.get("author", [])],
        "container": (m.get("container-title") or [None])[0],
        "volume": m.get("volume"),
        "issue": m.get("issue"),
        "pages": m.get("page"),
        "issued": parts[0],
        "abstract": re.sub(r"\s+", " ", re.sub(r"<.*?>", " ", m.get("abstract", ""))).strip() or None,
    }


def publisher_page(url):
    page = get(url)
    return {
        "kind": "publisher_page",
        "url": url,
        "title": (metas(page, "citation_title") or [None])[0],
        "abstract": (metas(page, "dc.description") or metas(page, "description") or [None])[0],
    }


FETCH = {"arxiv": arxiv, "crossref": crossref, "publisher_page": publisher_page}


def main():
    records = []
    for i, (kind, key, role) in enumerate(SOURCES):
        if i:
            time.sleep(3)
        try:
            rec = FETCH[kind](key)
        except Exception as e:  # keep going; record the failure honestly
            rec = {"kind": kind, "key": key, "error": repr(e)}
        rec["role"] = role
        records.append(rec)
    out = {
        "problem_id": PROBLEM_ID,
        "claim": CLAIM,
        "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "sources": records,
    }
    with open("evidence.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
