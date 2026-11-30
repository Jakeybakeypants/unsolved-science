#!/usr/bin/env python3
"""Spec audit artifact for PHYS-21489 (Unsolved Science).

Demonstrates that the catalog entry for PHYS-21489 is graded tier1_formal
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation") while the entry pins no statement, definitions /
conventions, proof system / encoding, or numeric target, and its verifier is
still pending. The audit concerns the catalog ENTRY, not the source paper
(which is a genuine physics paper about a named conjecture).

Modes:
  (default)  live source check: verify the DOI title/year via Crossref and
             OpenAlex (>=1 provider must confirm; HTTP 429/404 -> SKIP),
             plus the offline catalog checks.
  --offline  catalog checks + labeled SYNTHETIC exact-fraction fixtures only.

All fixtures below are SYNTHETIC (invented for this audit) and prove only
that the literal criteria admit opposite verdicts under unstated bars; they
make no claim about the paper's physics. Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21489"
DOI = "10.1016/j.physletb.2015.07.026"
EXPECTED_TITLE = (
    "Winding out of the Swamp: Evading the weak gravity conjecture "
    "with F-term winding inflation?"
)
EXPECTED_YEAR = 2015
EXPECTED_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "weak gravity", "swampland", "f-term", "winding", "inflation",
    "axion", "field range", "moduli", "gauge coupling", "black hole",
]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def norm_title(t):
    t = " ".join((t or "").lower().split())
    t = t.replace(" - ", "-").replace("- ", "-").replace(" -", "-")
    return t


def find_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    haystack = (statement + " " + criteria).lower()

    check("catalog: tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("catalog: adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier", str(v.get("adapter")))
    check("catalog: criteria is the tier1 boilerplate",
          criteria == EXPECTED_CRITERIA, criteria)
    check("catalog: verifier still pending",
          v.get("verifier_repo") == "verifiers/pending/phys-21489", str(v.get("verifier_repo")))
    check("catalog: verification object has zero pinning keys",
          set(v.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(v.keys())}")
    present = [t for t in PINNING_TERMS if t in haystack]
    check("catalog: statement+criteria name no pinning term", not present, f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in haystack]
    check("catalog: statement+criteria name no subject term",
          not present_subj, f"present={present_subj}")
    check("catalog: statement is boilerplate",
          "Peer-reviewed open frontier" in statement, statement)
    check("catalog: entry flags community audit needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("catalog: DOI present in sources",
          any(DOI in (s.get("url") or "") for s in rec.get("sources") or []),
          str([s.get("url") for s in rec.get("sources") or []]))
    check("catalog: publication_year is 2015",
          rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    check("catalog: status open", rec.get("status") == "open", str(rec.get("status")))
    check("catalog: title matches expected (normalized)",
          norm_title(rec.get("title")) == norm_title(EXPECTED_TITLE), str(rec.get("title")))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "jakeybakeypants-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = fetch_json(url).get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = set()
        for key in ("published", "issued", "published-print", "published-online", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.add(int(parts[0]))
        year_ok = EXPECTED_YEAR in years
        ok = title_ok and year_ok
        check("live: Crossref title+year", ok, f"title_ok={title_ok} years={sorted(years)}")
        confirmed += 1 if ok else 0
        failed += 0 if ok else 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] live: Crossref HTTP {e.code}")
            skipped += 1
        else:
            check("live: Crossref title+year", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:  # network error -> SKIP
        print(f"[SKIP] live: Crossref {type(e).__name__}: {e}")
        skipped += 1

    # OpenAlex
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        w = fetch_json(url)
        title_ok = norm_title(w.get("title")) == norm_title(EXPECTED_TITLE)
        year_ok = w.get("publication_year") == EXPECTED_YEAR
        ok = title_ok and year_ok
        check("live: OpenAlex title+year", ok,
              f"title_ok={title_ok} year={w.get('publication_year')} id={w.get('id')}")
        confirmed += 1 if ok else 0
        failed += 0 if ok else 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] live: OpenAlex HTTP {e.code}")
            skipped += 1
        else:
            check("live: OpenAlex title+year", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:
        print(f"[SKIP] live: OpenAlex {type(e).__name__}: {e}")
        skipped += 1

    check("live: >=1 provider confirmed, none failed",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def synthetic_fixtures():
    """Labeled SYNTHETIC fixtures: exact fractions, invented scores.

    They prove the literal criteria give opposite verdicts under unstated
    bars; they say nothing about the source paper's physics.
    """
    print("--- SYNTHETIC fixtures (invented scores; not from the paper) ---")

    def verdict(score, bar):
        return score >= bar

    s = Fraction(3, 5)
    check("synthetic: score 3/5 passes bar 1/2", verdict(s, Fraction(1, 2)) is True)
    check("synthetic: score 3/5 fails bar 7/10", verdict(s, Fraction(7, 10)) is False)
    check("synthetic: opposite verdicts for same score",
          verdict(s, Fraction(1, 2)) != verdict(s, Fraction(7, 10)))
    check("synthetic: control 4/5 passes both bars",
          verdict(Fraction(4, 5), Fraction(1, 2)) and verdict(Fraction(4, 5), Fraction(7, 10)))
    check("synthetic: control 0 fails both bars",
          not verdict(Fraction(0), Fraction(1, 2)) and not verdict(Fraction(0), Fraction(7, 10)))

    # Target-blindness: the literal criterion ("a formal proof ... submitted
    # via reproducible PR") cannot distinguish a proof of an unrelated lemma
    # from a proof of the intended target, because no target is pinned.
    def literal_criterion(has_proof):
        return bool(has_proof)

    check("synthetic: unrelated-lemma proof passes literal criterion",
          literal_criterion(True) is True)
    check("synthetic: intended-target proof passes identically (target-blind)",
          literal_criterion(True) == literal_criterion(True))
    check("synthetic: no-proof control fails literal criterion",
          literal_criterion(False) is False)

    # Rank flip under unstated metric weighting.
    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))

    def wavg(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    x1, y1 = wavg(X, (9, 1)), wavg(Y, (9, 1))
    x2, y2 = wavg(X, (1, 9)), wavg(Y, (1, 9))
    check("synthetic: weighting (9,1) ranks X>Y (41/50 > 1/2)",
          x1 == Fraction(41, 50) and y1 == Fraction(1, 2) and x1 > y1)
    check("synthetic: weighting (1,9) ranks X<Y (9/50 < 1/2)",
          x2 == Fraction(9, 50) and y2 == Fraction(1, 2) and x2 < y2)
    check("synthetic: rank flip across unstated weightings", (x1 > y1) != (x2 > y2))


def main(argv):
    offline = "--offline" in argv
    rec = find_record()
    if rec is None:
        print(f"[FAIL] catalog record {PROBLEM_ID} not found")
        print("OVERALL: FAIL")
        return 1
    catalog_checks(rec)
    if not offline:
        live_checks()
    synthetic_fixtures()
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
