#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22105 (Unsolved Science).

FORM-22105 catalog entry: "Isoparametric foliation and Yau conjecture on the
first eigenvalue" (2013, DOI 10.4310/jdg/1370979337), graded tier1_formal /
exact_numeric_verifier with verifier verifiers/pending/form-22105.

This artifact does NOT claim the source paper lacks a target (it is a genuine
math paper about a named conjecture). It demonstrates a concrete failure in
the *catalog entry*: the entry demands a formal proof / zero-approximation
numeric verification but pins no statement, definitions/conventions, proof
system/encoding, or numeric target, so the literal criteria are target-blind
and admit opposite verdicts under unstated bars.

Modes:
  live (default): catalog checks + SYNTHETIC fixtures + live DOI identity
                  check via Crossref and OpenAlex (>=1 provider must
                  confirm; HTTP 429/404 treated as SKIP).
  --offline:      catalog checks + SYNTHETIC fixtures only.

All numeric fixtures below are SYNTHETIC exact-fraction illustrations, not
measurements of the paper or of any real submission.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22105"
DOI = "10.4310/jdg/1370979337"
EXPECTED_TITLE = "Isoparametric foliation and Yau conjecture on the first eigenvalue"
EXPECTED_YEAR = 2013

# Terms that would pin a formal/numeric target if present in statement+criteria.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
# Subject terms of the source paper; the entry should name its subject.
SUBJECT_TERMS = [
    "yau", "eigenvalue", "isoparametric", "foliation", "laplacian",
    "manifold", "minimal hypersurface",
]
PINNING_KEYS = {
    "statement", "theorem", "conjecture", "definitions", "conventions",
    "proof_system", "encoding", "numeric_target", "bound", "tolerance",
    "dataset", "metric", "weighting", "baseline",
}

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def norm_title(s):
    return " ".join(str(s).lower().split())


def catalog_checks():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if not check("catalog record exists", rec is not None, PROBLEM_ID):
        return
    check("catalog title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("catalog year matches", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog source is the DOI", src == f"https://doi.org/{DOI}", src)
    check("entry flags spec audit needed", rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22105",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria", "")
    check("criteria demand formal proof", "Formal proof (Lean 4 / Coq)" in criteria)
    check("criteria demand zero approximation", "zero approximation" in criteria)
    extra_keys = set(ver.keys()) & PINNING_KEYS
    check("verification object has zero pinning keys", not extra_keys,
          f"keys={sorted(ver.keys())}")
    text = (rec.get("statement", "") + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", not present, f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", not present_subj,
          f"present={present_subj}")


def synthetic_fixtures():
    print("SYNTHETIC exact-fraction fixtures (illustrative, not measurements):")
    # Opposite verdicts under unstated bars: same score, two unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # Target-blindness: the literal criterion only asks "is there a formal
    # proof?", so an unrelated-lemma proof passes identically to a proof of
    # the intended (unpinned) target.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion(True) == literal_criterion(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_criterion(False) is False)
    # Rank flip under unstated weighting.
    def weighted(pair, weights):
        return (pair[0] * weights[0] + pair[1] * weights[1]) / (weights[0] + weights[1])
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    check("SYNTHETIC rank flip: X>Y under weighting (9,1)",
          weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)",
          weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def crossref_years(msg):
    years = []
    for key in ("issued", "published-print", "published-online", "created"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
        if parts and isinstance(parts[0], int):
            years.append(parts[0])
    return years


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}").get("message", {})
        title = (msg.get("title") or [""])[0]
        years = crossref_years(msg)
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        ok = title_ok and year_ok
        check("Crossref confirms DOI identity", ok,
              f"title={title!r} years={years}")
        confirmed += ok
        failed += (not ok)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
            skipped += 1
        else:
            check("Crossref confirms DOI identity", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:  # network failure -> skip, other provider may confirm
        print(f"[SKIP] Crossref unreachable: {e}")
        skipped += 1
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = work.get("display_name") or work.get("title") or ""
        year = work.get("publication_year")
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
        ok = title_ok and year_ok
        check("OpenAlex confirms DOI identity", ok,
              f"id={work.get('id')} title={title!r} year={year}")
        confirmed += ok
        failed += (not ok)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
            skipped += 1
        else:
            check("OpenAlex confirms DOI identity", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:
        print(f"[SKIP] OpenAlex unreachable: {e}")
        skipped += 1
    check("at least one provider confirms, none fail",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv[1:]
    print(f"FORM-22105 spec-audit artifact ({'offline' if offline else 'live'} mode)")
    catalog_checks()
    synthetic_fixtures()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
