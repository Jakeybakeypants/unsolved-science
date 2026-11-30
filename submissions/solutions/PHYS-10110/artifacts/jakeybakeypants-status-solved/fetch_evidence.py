#!/usr/bin/env python3
"""Fetch primary bibliographic records for the results that resolve PHYS-10110.

Stdlib only (urllib + json). Run from this folder: `python3 fetch_evidence.py`.
For each reference it fetches the arXiv abstract page (export.arxiv.org/abs/<id>,
reading the citation_* meta tags) and, when a DOI is known, the Crossref record
(api.crossref.org/works/<doi>), then writes evidence.json next to this script.
"""
import datetime
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request

PROBLEM_ID = "PHYS-10110"
CLAIM = "A deconfined, strongly interacting quark-gluon plasma was announced at the CERN SPS (2000), established by the four RHIC experiments' assessments (Nucl. Phys. A 757, 2005) and confirmed at the LHC (ALICE, 2010)."
REFS = [
    {
        "role": "CERN SPS assessment (2000)",
        "arxiv": "nucl-th/0002042"
    },
    {
        "role": "RHIC white paper: BRAHMS",
        "arxiv": "nucl-ex/0410020"
    },
    {
        "role": "RHIC white paper: PHOBOS",
        "arxiv": "nucl-ex/0410022"
    },
    {
        "role": "RHIC white paper: STAR",
        "arxiv": "nucl-ex/0501009"
    },
    {
        "role": "RHIC white paper: PHENIX",
        "arxiv": "nucl-ex/0410003"
    },
    {
        "role": "LHC confirmation: ALICE elliptic flow",
        "arxiv": "1011.3914"
    }
]

UA = {"User-Agent": "unsolved-science-evidence-fetch/1.0 (stdlib urllib)"}


def get(url, tries=4):
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # network hiccup or rate limit: back off and retry
            last = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"failed to fetch {url}: {last}")


def arxiv_record(aid):
    url = "https://export.arxiv.org/abs/" + aid
    page = get(url)

    def meta(name):
        return [html.unescape(x) for x in re.findall(
            r'<meta name="citation_%s" content="(.*?)"' % name, page, re.S)]

    title = meta("title")
    date = meta("date")
    doi = meta("doi")
    return {
        "url": url,
        "title": title[0] if title else None,
        "authors": meta("author"),
        "first_version_date": date[0] if date else None,
        "doi": doi[0].split()[0] if doi and doi[0].split() else None,
    }


def crossref_record(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/()")
    m = json.loads(get(url))["message"]
    issued = (m.get("issued") or {}).get("date-parts") or [[None]]
    authors = []
    for a in m.get("author", []) or []:
        authors.append(a.get("name") or " ".join(x for x in (a.get("given"), a.get("family")) if x))
    return {
        "url": url,
        "title": (m.get("title") or [None])[0],
        "container": (m.get("container-title") or [None])[0],
        "volume": m.get("volume"),
        "page": m.get("page") or m.get("article-number"),
        "year": issued[0][0],
        "authors_first": authors[:5],
        "author_count": len(authors),
        "type": m.get("type"),
    }


def main():
    out = {
        "problem_id": PROBLEM_ID,
        "claim": CLAIM,
        "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "references": [],
    }
    for ref in REFS:
        rec = {"role": ref["role"]}
        if ref.get("arxiv"):
            rec["arxiv_id"] = ref["arxiv"]
            a = arxiv_record(ref["arxiv"])
            rec["arxiv"] = {k: v for k, v in a.items() if k != "authors"}
            rec["arxiv"]["authors_first"] = a["authors"][:5]
            rec["arxiv"]["author_count"] = len(a["authors"])
            time.sleep(3)
        doi = ref.get("doi") or (rec.get("arxiv") or {}).get("doi")
        if doi:
            rec["doi"] = doi
            rec["crossref"] = crossref_record(doi)
            time.sleep(1)
        out["references"].append(rec)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "evidence.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    for r in out["references"]:
        t = (r.get("crossref") or r.get("arxiv") or {}).get("title")
        v = (r.get("crossref") or {}).get("container") or "arXiv preprint"
        y = (r.get("crossref") or {}).get("year") or (r.get("arxiv") or {}).get("first_version_date")
        print(f"{r.get('arxiv_id') or r.get('doi')}: {t} | {v} | {y}")


if __name__ == "__main__":
    main()
