#!/usr/bin/env python3
"""Fetch primary bibliographic records showing that FORM-22055 is already resolved.

Stdlib only (urllib + json). Run from this folder; it writes evidence.json here.
Crossref records come from https://api.crossref.org/works/<doi>; arXiv records
from the citation_* meta tags of https://export.arxiv.org/abs/<id>.
"""
import datetime
import html
import json
import os
import re
import urllib.request

PROBLEM_ID = "FORM-22055"
CLAIM = "Gaussian optimizer (minimum output entropy and Gaussian additivity) conjecture for gauge-covariant/contravariant bosonic Gaussian channels: proved by V. Giovannetti, A. S. Holevo and R. Garcia-Patron, Comm. Math. Phys. 334 (2015)."
SOURCES = [
    {
        "kind": "crossref",
        "doi": "10.1007/s00220-014-2150-6",
        "role": "resolving paper (the entry's own cited source)"
    },
    {
        "kind": "arxiv",
        "id": "1312.2251",
        "role": "arXiv version of the resolving paper (abstract states the scope)"
    },
    {
        "kind": "arxiv",
        "id": "1707.02117",
        "role": "follow-up: q = p norm case for all Gaussian channels"
    }
]
UA = {"User-Agent": "unsolved-science-status-audit/1.0 (stdlib urllib)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def crossref(doi):
    url = "https://api.crossref.org/works/" + doi
    m = json.loads(get(url))["message"]
    year = None
    for key in ("published-print", "published-online", "issued", "published"):
        parts = (m.get(key) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            year = parts[0][0]
            break
    authors = [" ".join(x for x in (a.get("given"), a.get("family")) if x) or a.get("name", "")
               for a in m.get("author", [])]
    return {
        "kind": "crossref",
        "url": url,
        "doi": m.get("DOI"),
        "doi_url": "https://doi.org/" + m.get("DOI", doi),
        "title": " ".join(m.get("title") or []),
        "authors": authors,
        "year": year,
        "venue": " ".join(m.get("container-title") or []),
        "volume": m.get("volume"),
        "issue": m.get("issue"),
        "page": m.get("page"),
        "publisher": m.get("publisher"),
        "type": m.get("type"),
    }


def arxiv(aid):
    url = "https://export.arxiv.org/abs/" + aid
    page = get(url)

    def metas(name):
        return [html.unescape(v) for v in
                re.findall(r'<meta name="%s" content="([^"]*)"' % re.escape(name), page)]

    date = (metas("citation_date") or [""])[0]
    return {
        "kind": "arxiv",
        "url": url,
        "arxiv_id": (metas("citation_arxiv_id") or [aid])[0],
        "title": (metas("citation_title") or [""])[0],
        "authors": metas("citation_author"),
        "date": date,
        "year": int(date[:4]) if date[:4].isdigit() else None,
        "venue": "arXiv preprint",
        "abstract": (metas("citation_abstract") or [""])[0],
    }


def main():
    records = []
    for s in SOURCES:
        try:
            rec = crossref(s["doi"]) if s["kind"] == "crossref" else arxiv(s["id"])
            rec["role"] = s.get("role", "")
            rec["ok"] = bool(rec.get("title"))
        except Exception as exc:  # keep going; record the failure honestly
            rec = {"kind": s["kind"], "role": s.get("role", ""), "ok": False, "error": repr(exc),
                   "source": s}
        records.append(rec)
    out = {
        "problem_id": PROBLEM_ID,
        "claim": CLAIM,
        "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "records": records,
        "all_ok": all(r.get("ok") for r in records),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "evidence.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    for r in records:
        print(r.get("ok"), r.get("title"), r.get("year"), r.get("venue"))
    return 0 if out["all_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
