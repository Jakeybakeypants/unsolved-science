#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21087.

Catalog entry PHYS-21087 ("Traffic conflict techniques for road safety
analysis: open questions and some insights", 2014, DOI 10.1139/cjce-2013-0558)
is graded tier1_formal / exact_numeric_verifier: "Formal proof (Lean 4 / Coq)
or exact algebraic/numeric verification with zero approximation, submitted
via reproducible PR." Its verifier is still pending
(verifiers/pending/phys-21087), its statement is boilerplate, and neither the
statement nor the criteria name any formalizable target (no theorem,
conjecture, definition, model, dataset, metric, bound, tolerance, encoding,
or weighting) -- not even the paper's subject terms.

This artifact:
  * live mode (default): confirms the source identity (title + year) for the
    DOI via Crossref and OpenAlex. Requires >=1 provider to CONFIRM; HTTP
    429/404 and network errors are treated as SKIP.
  * --offline mode: re-reads the catalog record from the physical-sciences
    shard and runs exact catalog checks, then proves -- with labeled
    SYNTHETIC exact-fraction fixtures -- that the literal criteria are
    target-blind and yield opposite verdicts under unstated bars/weightings.

The synthetic fixtures are illustrative only: they make no claim about the
source paper's subject matter. Python 3.12 standard library only.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from fractions import Fraction

PROBLEM_ID = "PHYS-21087"
DOI = "10.1139/cjce-2013-0558"
EXPECTED_TITLE = ("Traffic conflict techniques for road safety analysis: "
                  "open questions and some insights")
EXPECTED_YEAR = 2014

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "traffic", "conflict", "road safety", "crash", "vehicle", "road user",
]
PINNING_KEYS = {
    "theorem", "conjecture", "statement_formal", "dataset", "metric",
    "bound", "tolerance", "encoding", "weighting", "threshold", "target",
    "formalization", "proof_system",
}

results = []


def record(name, ok, detail=""):
    results.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def find_shard():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(here, "..", "..", "..", "..", "web", "data", "shards",
                     "physical-sciences.json"),
        os.path.join(os.getcwd(), "web", "data", "shards",
                     "physical-sciences.json"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return os.path.normpath(c)
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    with open(shard, "r", encoding="utf-8") as f:
        data = json.load(f)
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    record("catalog record found in shard", rec is not None)
    if rec is None:
        return
    record("title matches expected", rec.get("title") == EXPECTED_TITLE,
           rec.get("title", ""))
    record("publication_year == 2014", rec.get("publication_year") == 2014,
           str(rec.get("publication_year")))
    record("status is open", rec.get("status") == "open", rec.get("status", ""))
    ver = rec.get("verification") or {}
    record("tier is tier1_formal", ver.get("tier") == "tier1_formal",
           ver.get("tier", ""))
    record("adapter is exact_numeric_verifier",
           ver.get("adapter") == "exact_numeric_verifier",
           ver.get("adapter", ""))
    record("verifier is pending (not implemented)",
           (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
           ver.get("verifier_repo", ""))
    criteria = ver.get("criteria") or ""
    record("criteria demand a formal proof",
           "Formal proof" in criteria, criteria[:60] + "...")
    record("verification object has zero pinning keys",
           not (set(ver.keys()) & PINNING_KEYS),
           "keys=" + ",".join(sorted(ver.keys())))
    text = ((rec.get("statement") or "") + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in text]
    record("statement+criteria name no pinning term", not found,
           "found=" + ",".join(found) if found else "none")
    record("entry itself flags spec_audit needed",
           rec.get("spec_audit") == "community_audit_needed",
           rec.get("spec_audit", ""))


def synthetic_fixtures():
    """Labeled SYNTHETIC fixtures (exact fractions). Illustrative only:
    they show what the literal, unpinned criteria cannot decide."""
    print("--- SYNTHETIC fixtures (illustrative; no claim about the paper) ---")

    def passes_bar(score, bar):
        return score >= bar

    score = Fraction(3, 5)
    record("SYNTHETIC: score 3/5 passes unstated bar 1/2",
           passes_bar(score, Fraction(1, 2)) is True, "3/5 >= 1/2")
    record("SYNTHETIC: score 3/5 fails unstated bar 7/10 (opposite verdict)",
           passes_bar(score, Fraction(7, 10)) is False, "3/5 < 7/10")
    record("SYNTHETIC control: 4/5 passes both bars",
           passes_bar(Fraction(4, 5), Fraction(1, 2)) and
           passes_bar(Fraction(4, 5), Fraction(7, 10)))
    record("SYNTHETIC control: 0 fails both bars",
           not passes_bar(Fraction(0), Fraction(1, 2)) and
           not passes_bar(Fraction(0), Fraction(7, 10)))

    def literal_formal_verdict(has_formal_proof):
        # The literal criteria accept "a formal proof" without pinning
        # WHICH statement the proof must establish.
        return has_formal_proof

    record("SYNTHETIC: intended-target proof passes literal criterion",
           literal_formal_verdict(True) is True)
    record("SYNTHETIC: unrelated-lemma proof passes identically (target-blind)",
           literal_formal_verdict(True) is True)
    record("SYNTHETIC control: no proof fails literal criterion",
           literal_formal_verdict(False) is False)

    # Weighting rank flip: X=(9,1), Y=(5,5) under weights (9,1) vs (1,9).
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    x, y = (9, 1), (5, 5)
    record("SYNTHETIC: X>Y under weighting (9,1): 82>50",
           weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50 and
           weighted(x, (9, 1)) > weighted(y, (9, 1)))
    record("SYNTHETIC: X<Y under weighting (1,9): 18<50 (rank flip)",
           weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50 and
           weighted(x, (1, 9)) < weighted(y, (1, 9)))


def http_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def title_match(got):
    norm = lambda s: " ".join((s or "").lower().replace(":", " ").split())
    return norm(got) == norm(EXPECTED_TITLE)


def live_checks():
    confirmed = failed = skipped = 0

    # Crossref
    try:
        data = http_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        ok = title_match(titles[0]) and any(
            abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if ok:
            confirmed += 1
            print(f"CONFIRMED  Crossref title+year (years={years})")
        else:
            failed += 1
            print(f"FAILED  Crossref (title={titles[0]!r}, years={years})")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP  Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"FAILED  Crossref HTTP {e.code}")
    except Exception as e:  # network etc.
        skipped += 1
        print(f"SKIP  Crossref error: {e}")

    # OpenAlex
    try:
        data = http_json(f"https://api.openalex.org/works/doi:{DOI}")
        year = data.get("publication_year")
        ok = title_match(data.get("title")) and (
            year is not None and abs(year - EXPECTED_YEAR) <= 1)
        if ok:
            confirmed += 1
            print(f"CONFIRMED  OpenAlex title+year (year={year}, "
                  f"id={data.get('id')})")
        else:
            failed += 1
            print(f"FAILED  OpenAlex (title={data.get('title')!r}, year={year})")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP  OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"FAILED  OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP  OpenAlex error: {e}")

    print(f"live summary: confirmed={confirmed} failed={failed} skipped={skipped}")
    return confirmed >= 1 and failed == 0


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        catalog_checks()
        synthetic_fixtures()
        ok = all(o for _, o in results)
        print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
              f"({sum(o for _, o in results)}/{len(results)} checks)")
        return 0 if ok else 1
    ok = live_checks()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
