#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22073 (Unsolved Science).

Catalog entry: "A geometric perspective on the Breuil-Mezard conjecture"
(2013, DOI 10.1017/s147474801300011x), graded tier1_formal /
exact_numeric_verifier with verifier verifiers/pending/form-22073.

This audit is about the CATALOG ENTRY, not the source paper. The source
paper is a genuine mathematics paper about a named conjecture; this
artifact does not claim the paper lacks a target. It demonstrates that
the catalog entry pins no statement, definitions/conventions, proof
system/encoding, or numeric target, so the literal tier1 criteria are
target-blind and admit opposite verdicts under unstated bars.

Modes:
  (default)  Live: catalog checks + Crossref/OpenAlex identity checks
             for the DOI (require >=1 provider confirm; 429/404 = SKIP).
  --offline  Catalog checks + labeled SYNTHETIC exact-fraction fixtures.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import argparse
import json
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22073"
DOI = "10.1017/s147474801300011x"
EXPECTED_TITLE = "A geometric perspective on the Breuil\u2013M\u00e9zard conjecture"
EXPECTED_YEAR = 2013
SHARD_REL = "web/data/shards/formal-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
SUBJECT_TERMS = ["breuil", "mezard", "m\u00e9zard", "galois", "representation"]

checks_run = 0
checks_failed = 0


def check(name, ok, detail=""):
    global checks_run, checks_failed
    checks_run += 1
    if ok:
        print(f"PASS {name}" + (f" ({detail})" if detail else ""))
    else:
        checks_failed += 1
        print(f"FAIL {name}" + (f" ({detail})" if detail else ""))


def find_shard():
    candidates = []
    here = Path(__file__).resolve()
    for parent in [Path.cwd(), *here.parents]:
        candidates.append(parent / SHARD_REL)
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item, shard
    return None, shard


def normalize_title(text):
    text = unicodedata.normalize("NFKC", text or "")
    for dash in ["\u2010", "\u2011", "\u2012", "\u2013", "\u2014", "\u2212"]:
        text = text.replace(dash, "-")
    return " ".join(text.casefold().split())


def catalog_checks(record):
    check("catalog: record found", record is not None)
    if record is None:
        return
    check("catalog: id matches", record.get("id") == PROBLEM_ID,
          str(record.get("id")))
    check("catalog: title matches",
          normalize_title(record.get("title")) == normalize_title(EXPECTED_TITLE),
          str(record.get("title")))
    check("catalog: publication_year 2013",
          record.get("publication_year") == EXPECTED_YEAR,
          str(record.get("publication_year")))
    ver = record.get("verification") or {}
    check("catalog: tier is tier1_formal",
          ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("catalog: adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier",
          str(ver.get("adapter")))
    check("catalog: verifier pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22073",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    check("catalog: criteria demand formal proof",
          "Formal proof" in criteria and "Lean 4" in criteria,
          criteria[:80])
    pinning_keys = set(ver.keys()) - {
        "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("catalog: verification has zero pinning keys",
          pinning_keys == set(), f"extra={sorted(pinning_keys)}")
    statement = record.get("statement") or ""
    check("catalog: statement is boilerplate",
          "Peer-reviewed open frontier" in statement, statement[:60])
    text = (statement + " " + criteria).casefold()
    present = [t for t in PINNING_TERMS if t in text]
    check("catalog: statement+criteria name no pinning term",
          present == [], f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    check("catalog: statement+criteria name no subject term",
          subj == [], f"present={subj}")
    check("catalog: entry flags community_audit_needed",
          record.get("spec_audit") == "community_audit_needed",
          str(record.get("spec_audit")))
    sources = record.get("sources") or []
    url = (sources[0].get("url") if sources else "") or ""
    check("catalog: source URL is the DOI",
          url == f"https://doi.org/{DOI}", url)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 Muse spec-audit"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        url = ("https://api.crossref.org/works/"
               + urllib.parse.quote(DOI, safe=""))
        status, body = fetch_json(url)
        msg = body.get("message") or {}
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published", "published-print", "published-online",
                    "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        ok = (normalize_title(title) == normalize_title(EXPECTED_TITLE)
              and EXPECTED_YEAR in years)
        if ok:
            confirmed += 1
            print(f"PASS live: Crossref CONFIRMED years={years}")
        else:
            failed += 1
            print(f"FAIL live: Crossref title={title!r} years={years}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"SKIP live: Crossref HTTP {exc.code}")
        else:
            failed += 1
            print(f"FAIL live: Crossref HTTP {exc.code}")
    except Exception as exc:  # network error: treat as skip, require other
        skipped += 1
        print(f"SKIP live: Crossref {type(exc).__name__}: {exc}")
    # OpenAlex
    try:
        url = ("https://api.openalex.org/works/doi:"
               + urllib.parse.quote(DOI, safe=""))
        status, body = fetch_json(url)
        title = body.get("title") or body.get("display_name") or ""
        year = body.get("publication_year")
        ok = (normalize_title(title) == normalize_title(EXPECTED_TITLE)
              and year == EXPECTED_YEAR)
        if ok:
            confirmed += 1
            print(f"PASS live: OpenAlex CONFIRMED id={body.get('id')} year={year}")
        else:
            failed += 1
            print(f"FAIL live: OpenAlex title={title!r} year={year}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"SKIP live: OpenAlex HTTP {exc.code}")
        else:
            failed += 1
            print(f"FAIL live: OpenAlex HTTP {exc.code}")
    except Exception as exc:
        skipped += 1
        print(f"SKIP live: OpenAlex {type(exc).__name__}: {exc}")
    print(f"live summary: confirmed={confirmed} skipped={skipped} "
          f"failed={failed}")
    check("live: >=1 provider confirms and none fail",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} failed={failed}")


def offline_fixtures():
    print("SYNTHETIC fixtures (labeled synthetic; exact Fractions):")
    # Opposite verdicts under unstated bars: score 3/5.
    score = Fraction(3, 5)
    check("synthetic: 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("synthetic: 3/5 fails bar 7/10", not (score >= Fraction(7, 10)))
    # Controls.
    check("synthetic: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2)
          and Fraction(4, 5) >= Fraction(7, 10))
    check("synthetic: control 0 fails both bars",
          not (Fraction(0) >= Fraction(1, 2))
          and not (Fraction(0) >= Fraction(7, 10)))
    # Target-blind: literal criterion only asks "is there a formal proof?"
    def literal_verdict(has_proof, target_match):
        return bool(has_proof)  # target_match is ignored: not pinned
    check("synthetic: unrelated-lemma proof passes literal criterion",
          literal_verdict(True, False) is True)
    check("synthetic: intended-target proof passes identically",
          literal_verdict(True, True) == literal_verdict(True, False))
    check("synthetic: no-proof control fails literal criterion",
          literal_verdict(False, False) is False)
    # Rank flip under unstated weighting: X(9,1) vs Y(5,5).
    def weighted(pair, weights):
        return pair[0] * weights[0] + pair[1] * weights[1]
    x, y = (9, 1), (5, 5)
    check("synthetic: rank flip weighting (9,1): X 82 > Y 50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("synthetic: rank flip weighting (1,9): X 18 < Y 50",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    record, shard = load_record()
    print(f"shard: {shard}")
    catalog_checks(record)
    if args.offline:
        offline_fixtures()
    else:
        live_checks()
    total = checks_run
    passed = total - checks_failed
    if checks_failed == 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
