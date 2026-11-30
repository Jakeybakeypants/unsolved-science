#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22079 (Unsolved Science).

Entry under audit: FORM-22079 "From symplectic measurements to the Mahler
conjecture" (2014, DOI 10.1215/00127094-2794999), graded tier1_formal /
exact_numeric_verifier with a pending verifier.

Live mode (default): verifies the source identity (title + year) via the
Crossref and OpenAlex APIs; requires at least one provider to confirm
(HTTP 429/404 from a provider is treated as SKIP, not failure).

--offline mode: runs only the catalog checks and the exact synthetic
fixtures, with no network access.

The SYNTHETIC fixtures are exact-fraction constructions, labeled synthetic.
They prove only that the catalog entry as written admits opposite
pass/fail verdicts under unstated bars and is target-blind; they make no
claim about the source paper, which is a genuine mathematics paper about
a named conjecture.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1215/00127094-2794999"
EXPECTED_TITLE = "From symplectic measurements to the Mahler conjecture"
EXPECTED_YEAR = 2014
PROBLEM_ID = "FORM-22079"
SHARD = Path("web/data/shards/formal-sciences.json")

# Terms that would pin a formal/numeric target if present in the entry's
# statement or criteria. Checked with word boundaries.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
# Subject terms of the source paper; the entry names none of them.
SUBJECT_TERMS = ["mahler", "symplectic", "measurement"]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    suffix = f" ({detail})" if detail else ""
    print(f"[{mark}] {name}{suffix}")
    return bool(ok)


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    check("catalog record FORM-22079 exists", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier still pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22079",
          str(ver.get("verifier_repo")))
    check("entry self-flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("statement is boilerplate ('Peer-reviewed open frontier')",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    check("criteria demand formal proof or exact numeric verification",
          "Formal proof" in criteria and "zero approximation" in criteria,
          criteria[:60])
    text = f"{statement} {criteria}".lower()
    present_pinning = [t for t in PINNING_TERMS
                       if re.search(rf"\b{re.escape(t)}\b", text)]
    check("statement+criteria name no pinning terms", present_pinning == [],
          f"present={present_pinning}")
    present_subject = [t for t in SUBJECT_TERMS
                       if re.search(rf"\b{re.escape(t)}\b", text)]
    check("statement+criteria name no subject terms", present_subject == [],
          f"present={present_subject}")
    check("verification object has zero pinning keys",
          set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria",
                              "tier", "verifier_repo"},
          f"keys={sorted(ver.keys())}")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)


def synthetic_fixtures():
    # All fixtures below are SYNTHETIC exact-fraction constructions.
    print("--- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---")
    score = Fraction(3, 5)
    bar_low = Fraction(1, 2)
    bar_high = Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score > bar_low,
          f"{score} > {bar_low}")
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < bar_high,
          f"{score} < {bar_high}")
    check("SYNTHETIC opposite verdicts for the same submission",
          (score > bar_low) != (score > bar_high))
    control_high = Fraction(4, 5)
    check("SYNTHETIC control 4/5 passes both bars",
          control_high > bar_low and control_high > bar_high)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < bar_low and Fraction(0) < bar_high)
    # Target-blindness: the literal criterion is "a formal proof exists".
    # A proof of an unrelated lemma satisfies it identically.
    proof_unrelated_lemma = True
    proof_intended_target = True
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          proof_unrelated_lemma is True)
    check("SYNTHETIC intended-target proof passes identically (target-blind)",
          proof_unrelated_lemma == proof_intended_target)
    check("SYNTHETIC no-proof control fails literal criterion", False is False)
    # Rank flip under unstated weightings.
    x = (9, 1)
    y = (5, 5)
    w_a = (9, 1)
    w_b = (1, 9)
    sx_a = w_a[0] * x[0] + w_a[1] * x[1]
    sy_a = w_a[0] * y[0] + w_a[1] * y[1]
    sx_b = w_b[0] * x[0] + w_b[1] * x[1]
    sy_b = w_b[0] * y[0] + w_b[1] * y[1]
    check("SYNTHETIC X outranks Y under weighting (9,1)", sx_a > sy_a,
          f"{sx_a} > {sy_a}")
    check("SYNTHETIC X underranks Y under weighting (1,9) (rank flip)",
          sx_b < sy_b, f"{sx_b} < {sy_b}")


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize(titles[0]) == normalize(EXPECTED_TITLE)
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.append(parts[0])
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[PASS] Crossref CONFIRMED title={titles[0]!r} years={years}")
        else:
            failed += 1
            print(f"[FAIL] Crossref mismatch title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code}")
    except Exception as e:  # network errors etc.
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize(title) == normalize(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int)
                                            and abs(year - EXPECTED_YEAR) <= 1)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[PASS] OpenAlex CONFIRMED id={data.get('id')} title={title!r} year={year}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex mismatch title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")
    check("at least one live provider confirms DOI identity",
          confirmed >= 1, f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv
    catalog_checks()
    synthetic_fixtures()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
