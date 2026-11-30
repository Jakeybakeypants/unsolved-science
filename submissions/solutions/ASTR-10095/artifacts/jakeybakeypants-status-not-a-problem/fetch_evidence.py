#!/usr/bin/env python3
"""Status audit evidence for ASTR-10095: fetch the live catalog entry and its source record.

Standard library only. Run from this folder:  python3 fetch_evidence.py
Writes evidence.json next to this script. Network: unsolvedscience.org plus the
source's primary record (Crossref, arXiv export API, OpenAlex or Wikipedia raw).
Runtime: a few seconds (each shard download is 2.5-3.6 MB). No randomness.
"""
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

CONFIG = json.loads(r"""
{
    "id": "ASTR-10095",
    "shard": "physical-sciences",
    "canonical": {},
    "sources": [
        {
            "kind": "wikipedia",
            "ref": "List_of_unsolved_problems_in_astronomy",
            "needles": [
                "Was this singular event",
                "Nature of [[Wow! signal]]"
            ]
        },
        {
            "kind": "wikipedia",
            "ref": "Wow!_signal",
            "needles": [
                "August 15, 1977",
                "72-second"
            ]
        },
        {
            "kind": "arxiv",
            "ref": "2408.08513"
        },
        {
            "kind": "arxiv",
            "ref": "2508.10657"
        }
    ],
    "source_keywords": [
        "nature of [[wow! signal]]",
        "was this singular event",
        "august 15, 1977",
        "1420.726",
        "astrophysical origin"
    ],
    "expected": {
        "source_record_mentions:nature of [[wow! signal]]": true,
        "source_record_mentions:was this singular event": true,
        "source_record_mentions:august 15, 1977": true,
        "source_record_mentions:1420.726": true,
        "source_record_mentions:astrophysical origin": true
    }
}
""")

UA = {"User-Agent": "unsolved-science-status-audit/1.0 (stdlib urllib)"}
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # rate limits (429) and transient errors: back off and retry
            last = e
            time.sleep(5 * (i + 1))
    raise RuntimeError(f"fetch failed: {url}: {last}")


def strip_tags(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s or "")).strip()


def crossref(doi):
    m = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/()")))["message"]
    return {
        "kind": "crossref",
        "doi": m.get("DOI"),
        "title": (m.get("title") or [None])[0],
        "container": (m.get("container-title") or [None])[0],
        "type": m.get("type"),
        "issued": m.get("issued", {}).get("date-parts"),
        "first_authors": [a.get("family") for a in m.get("author", [])][:3],
        "abstract_start": strip_tags(m.get("abstract"))[:700] or None,
    }


def arxiv(aid):
    t = get("https://export.arxiv.org/api/query?id_list=" + aid)
    e = t.split("<entry>", 1)[1]
    one = lambda tag: re.search(rf"<{tag}>(.*?)</{tag}>", e, re.S).group(1)
    return {
        "kind": "arxiv",
        "id": aid,
        "abs_url": "https://arxiv.org/abs/" + aid,
        "title": re.sub(r"\s+", " ", one("title")).strip(),
        "published": one("published"),
        "first_authors": re.findall(r"<name>(.*?)</name>", e)[:3],
        "abstract": re.sub(r"\s+", " ", one("summary")).strip(),
    }


def openalex(wid):
    m = json.loads(get("https://api.openalex.org/works/" + wid))
    inv = m.get("abstract_inverted_index") or {}
    words = sorted((p, w) for w, ps in inv.items() for p in ps)
    loc = m.get("primary_location") or {}
    return {
        "kind": "openalex",
        "id": wid,
        "title": m.get("display_name"),
        "year": m.get("publication_year"),
        "type": m.get("type"),
        "doi": m.get("doi"),
        "landing_page_url": loc.get("landing_page_url"),
        "source": (loc.get("source") or {}).get("display_name"),
        "authors": [a["author"]["display_name"] for a in m.get("authorships", [])][:3],
        "abstract": " ".join(w for _, w in words)[:1500] or None,
    }


def wikipedia(page, needles):
    t = get("https://en.wikipedia.org/w/index.php?title=" + urllib.parse.quote(page) + "&action=raw")
    clean = re.sub(r"<ref[^>]*/>", "", t)
    clean = re.sub(r"<ref.*?</ref>", "", clean, flags=re.S)
    lines = clean.splitlines()
    hits = {}
    for n in needles:
        for i, ln in enumerate(lines):
            if n in ln:
                hits[n] = lines[max(0, i - 2): i + 2]
                break
        else:
            hits[n] = None
    return {"kind": "wikipedia", "page": page, "url": "https://en.wikipedia.org/wiki/" + page, "context": hits}


def main():
    by_id = {}
    for sh in sorted({CONFIG["shard"], *CONFIG.get("canonical", {}).values()}):
        for p in json.loads(get(f"https://unsolvedscience.org/data/shards/{sh}.json")):
            by_id[p["id"]] = p
    entry = by_id.get(CONFIG["id"])
    if entry is None:
        print(CONFIG["id"], "not in live shard (already retired?)")
        sys.exit(1)
    keep = ("id", "title", "statement", "subfield", "source_type", "publication_year",
            "cited_by_count", "status", "spec_audit", "verification", "sources", "impact_rank")
    out = {
        "problem_id": CONFIG["id"],
        "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "catalog_entry": {k: entry.get(k) for k in keep if k in entry},
        "canonical_entries": {c: ({k: by_id[c].get(k) for k in ("id", "title", "statement", "sources", "status")}
                                  if c in by_id else None) for c in CONFIG.get("canonical", [])},
        "sources": [],
    }
    for s in CONFIG["sources"]:
        if s["kind"] == "crossref":
            out["sources"].append(crossref(s["ref"]))
        elif s["kind"] == "arxiv":
            out["sources"].append(arxiv(s["ref"]))
        elif s["kind"] == "openalex":
            out["sources"].append(openalex(s["ref"]))
        elif s["kind"] == "wikipedia":
            out["sources"].append(wikipedia(s["ref"], s.get("needles", [])))
        time.sleep(1)
    st = entry.get("statement", "")
    checks = {
        "statement_is_generic_ingest_template": st.startswith("Peer-reviewed open frontier"),
        "statement_contains_question_mark": "?" in st,
    }
    blob = json.dumps(out["sources"], ensure_ascii=False).lower()
    for kw in CONFIG.get("source_keywords", []):
        checks[f"source_record_mentions:{kw}"] = kw.lower() in blob
    for c in CONFIG.get("canonical", []):
        checks[f"canonical_present_in_live_catalog:{c}"] = out["canonical_entries"][c] is not None
    out["checks"] = checks
    out["expected"] = CONFIG.get("expected", {})
    ok = all(checks.get(k) == v for k, v in out["expected"].items())
    out["all_expected_checks_hold"] = ok
    with open(os.path.join(HERE, "evidence.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps(checks, indent=2))
    print("all_expected_checks_hold:", ok)
    sys.exit(0 if ok else 2)


if __name__ == "__main__":
    main()
