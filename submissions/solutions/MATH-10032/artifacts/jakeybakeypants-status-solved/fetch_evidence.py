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

PROBLEM_ID = "MATH-10032"
CLAIM = "Monomial conjecture holds for all Noetherian local rings: André proved the direct summand conjecture and the existence of big Cohen-Macaulay algebras in mixed characteristic (Publ. Math. IHES 127, 2018); Hochster had shown both imply the monomial conjecture (equivalence with the direct summand conjecture: J. Algebra 84, 1983)."
SOURCES = [
    [
        "crossref",
        "10.1007/s10240-017-0097-9",
        "resolving paper: André, La conjecture du facteur direct"
    ],
    [
        "crossref",
        "10.1016/0021-8693(83)90092-3",
        "Hochster 1983: monomial conjecture equivalent to direct summand conjecture"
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
