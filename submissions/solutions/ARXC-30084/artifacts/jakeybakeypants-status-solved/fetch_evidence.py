#!/usr/bin/env python3
"""Fetch the primary arXiv record for the paper that resolves this entry.

Stdlib only. Run from this folder: `python3 fetch_evidence.py`.
Writes evidence.json (title, authors, dates, abstract, exact URLs,
retrieval time in UTC). The arXiv id is the ARXIV_ID constant below.
"""
import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

PROBLEM_ID = "ARXC-30084"
ARXIV_ID = "1412.0969"
# DOI of a later journal version with the same title, or "" if none was found.
JOURNAL_DOI = "10.1007/978-3-662-48433-3_21"

API_URL = "https://export.arxiv.org/api/query?id_list=" + ARXIV_ID
ABS_URL = "https://arxiv.org/abs/" + ARXIV_ID
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}


def fetch(url, tries=5, need="<entry"):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "evidence-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read().decode("utf-8")
            if need in body:
                return body
            last = body[:200]
        except Exception as e:  # network / rate limit: retry
            last = repr(e)
        time.sleep(5 * (i + 1))
    raise SystemExit("could not fetch %s: %s" % (url, last))


def text(el, path):
    x = el.find(path, NS)
    return " ".join(x.text.split()) if x is not None and x.text else None


def main():
    root = ET.fromstring(fetch(API_URL))
    e = root.find("a:entry", NS)
    rec = {
        "problem_id": PROBLEM_ID,
        "retrieved_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "arXiv API (primary record)",
        "urls": {"api": API_URL, "abs": ABS_URL},
        "arxiv_id": ARXIV_ID,
        "entry_id": text(e, "a:id"),
        "title": text(e, "a:title"),
        "authors": [text(a, "a:name") for a in e.findall("a:author", NS)],
        "published": text(e, "a:published"),
        "updated": text(e, "a:updated"),
        "year": int(text(e, "a:published")[:4]),
        "venue": "arXiv preprint",
        "journal_ref": text(e, "arxiv:journal_ref"),
        "doi": text(e, "arxiv:doi"),
        "primary_category": (e.find("arxiv:primary_category", NS).get("term")
                             if e.find("arxiv:primary_category", NS) is not None else None),
        "abstract": text(e, "a:summary"),
    }
    if JOURNAL_DOI:
        cr_url = "https://api.crossref.org/works/" + JOURNAL_DOI
        m = json.loads(fetch(cr_url, need='"message"'))["message"]
        rec["urls"]["crossref"] = cr_url
        rec["journal_version"] = {
            "doi": m.get("DOI"),
            "title": (m.get("title") or [None])[0],
            "container": (m.get("container-title") or [None])[0],
            "year": (m.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "authors": [" ".join(x for x in (a.get("given"), a.get("family")) if x) for a in m.get("author", [])],
            "publisher": m.get("publisher"),
        }
    with open("evidence.json", "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps({k: rec.get(k) for k in ("title", "authors", "published", "journal_ref", "doi", "journal_version")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
