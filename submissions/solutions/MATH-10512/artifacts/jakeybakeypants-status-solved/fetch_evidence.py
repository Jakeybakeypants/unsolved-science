#!/usr/bin/env python3
"""Fetch primary bibliographic records showing that this catalog entry is already resolved.

Stdlib only. Run from this folder: it picks the problem id from the folder path
(submissions/solutions/<ID>/artifacts/...), fetches the arXiv abstract pages and
Crossref records listed for that id, and writes evidence.json next to itself.
"""
import datetime
import html
import json
import os
import re
import sys
import urllib.request

SOURCES = {
    "MATH-10532": {"doi": ["10.4007/annals.2019.190.3.6"], "arxiv": ["1907.00847"]},
    "MATH-10520": {"doi": ["10.1090/jams/1028"], "arxiv": ["2203.17207"]},
    "MATH-10523": {"doi": [], "arxiv": ["1905.02167"]},
    "MATH-10503": {"doi": ["10.4007/annals.2017.185.1.8"], "arxiv": ["1605.09223"]},
    "MATH-10522": {"doi": [], "arxiv": ["2001.02665"]},
    "MATH-10504": {"doi": [], "arxiv": ["1509.05363"]},
    "MATH-10498": {"doi": [], "arxiv": ["2502.06137"]},
    "MATH-10500": {"doi": ["10.1073/pnas.2420725122"], "arxiv": ["2410.02545"]},
    "MATH-10501": {"doi": ["10.4007/annals.2019.189.2.4"], "arxiv": ["1803.00498"]},
    "MATH-10492": {"doi": ["10.1145/3485628"], "arxiv": ["2001.04383"]},
    "MATH-10533": {"doi": ["10.4007/annals.2020.191.2.5"], "arxiv": ["1808.02923"]},
    "MATH-10528": {"doi": ["10.4007/annals.2020.192.1.5"], "arxiv": ["1907.04593"]},
    "MATH-10529": {"doi": ["10.4007/annals.2016.184.2.7", "10.1016/j.aim.2016.02.033"], "arxiv": ["1512.01565", "1401.3150"]},
    "MATH-10531": {"doi": ["10.1007/978-3-319-40970-2_15"], "arxiv": ["1605.00723"]},
    "MATH-10513": {"doi": ["10.1007/s10817-022-09623-5"], "arxiv": ["1910.03740"]},
    "MATH-10511": {"doi": ["10.5070/C64163843"], "arxiv": ["2303.10798"]},
    "MATH-10502": {"doi": [], "arxiv": ["1812.10454", "2101.07245"]},
    "MATH-10494": {"doi": ["10.1186/s40687-015-0044-7"], "arxiv": ["1503.01472"]},
    "MATH-10527": {"doi": [], "arxiv": ["2109.08788"]},
    "MATH-10525": {"doi": ["10.1007/s10878-025-01348-6"], "arxiv": ["1901.10316"]},
    "MATH-10514": {"doi": [], "arxiv": ["1711.04906"]},
    "MATH-10516": {"doi": ["10.4007/annals.2023.197.3.1"], "arxiv": ["1806.08816"]},
    "MATH-10517": {"doi": [], "arxiv": ["1708.00274"]},
    "MATH-10490": {"doi": ["10.4007/annals.2021.194.1.4"], "arxiv": ["2001.10276"]},
    "MATH-10530": {"doi": ["10.4007/annals.2017.185.3.2"], "arxiv": ["1505.04773"]},
    "MATH-10515": {"doi": ["10.1007/s00222-017-0752-2"], "arxiv": ["1611.08466"]},
    "MATH-10524": {"doi": ["10.1016/j.jctb.2019.11.008", "10.1016/j.jctb.2019.12.002"], "arxiv": ["1511.05020", "1612.07189"]},
    "MATH-10507": {"doi": ["10.1080/00029890.2025.2558484"], "arxiv": ["2403.13855"]},
    "MATH-10512": {"doi": ["10.1016/j.dam.2025.08.034"], "arxiv": ["2310.10816"]},
    "MATH-10505": {"doi": ["10.1090/jams/1049"], "arxiv": ["2108.10256", "2609.21977"]},
    "MATH-10509": {"doi": [], "arxiv": ["2605.10908"]},
}

UA = {"User-Agent": "unsolved-science-evidence-fetch/1.0 (stdlib urllib)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def meta(page, name):
    return [html.unescape(m) for m in re.findall(r'<meta name="%s" content="([^"]*)"' % name, page, re.S)]


def arxiv(aid):
    url = "https://export.arxiv.org/abs/" + aid
    page = get(url)
    jref = re.findall(r'class="tablecell jref">([^<]*)<', page)
    date = meta(page, "citation_date")
    return {
        "source": "arXiv",
        "url": url,
        "arxiv_id": aid,
        "title": (meta(page, "citation_title") or [None])[0],
        "authors": meta(page, "citation_author"),
        "first_version_date": date[0] if date else None,
        "doi": (meta(page, "citation_doi") or [None])[0],
        "journal_ref": jref[0].strip() if jref else None,
        "abstract": (meta(page, "citation_abstract") or [None])[0],
    }


def crossref(doi):
    url = "https://api.crossref.org/works/" + doi
    m = json.loads(get(url))["message"]
    issued = (m.get("issued") or {}).get("date-parts") or [[None]]
    return {
        "source": "Crossref",
        "url": url,
        "doi": m.get("DOI"),
        "title": (m.get("title") or [None])[0],
        "authors": [" ".join(x for x in (a.get("given"), a.get("family")) if x) for a in m.get("author", [])],
        "venue": (m.get("container-title") or [None])[0],
        "volume": m.get("volume"),
        "issue": m.get("issue"),
        "page": m.get("page"),
        "year": issued[0][0],
        "type": m.get("type"),
    }


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    pid = next((p for p in here.split(os.sep) if p in SOURCES), None)
    if pid is None and len(sys.argv) > 1:
        pid = sys.argv[1]
    if pid not in SOURCES:
        sys.exit("cannot tell which problem id this folder belongs to")
    records, errors = [], []
    for aid in SOURCES[pid]["arxiv"]:
        try:
            records.append(arxiv(aid))
        except Exception as e:  # keep going; record the failure
            errors.append({"arxiv": aid, "error": repr(e)})
    for doi in SOURCES[pid]["doi"]:
        try:
            records.append(crossref(doi))
        except Exception as e:
            errors.append({"doi": doi, "error": repr(e)})
    out = {
        "problem_id": pid,
        "retrieved_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "urls": [r["url"] for r in records],
        "records": records,
        "errors": errors,
    }
    with open(os.path.join(here, "evidence.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("%s: %d records, %d errors" % (pid, len(records), len(errors)))
    return 1 if errors or not records else 0


if __name__ == "__main__":
    sys.exit(main())
