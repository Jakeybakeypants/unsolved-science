#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22104.

Problem: FORM-22104 — "Strong Monogamy Conjecture for Multiqubit
Entanglement: The Four-Qubit Case" (2014, DOI 10.1103/physrevlett.113.110501).

Audit target: the catalog ENTRY's acceptance criteria, not the source paper.
The source paper is a genuine physics/math paper about a named conjecture;
this audit makes no claim that the paper itself lacks a formalizable target.
The loophole is that the catalog entry grades the entry tier1_formal
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation") while pinning no statement, definitions/conventions,
proof system/encoding, or numeric target, with a pending verifier. The
literal criteria are therefore target-blind and admit opposite verdicts
under unstated bars.

Modes:
  live (default): catalog checks + SYNTHETIC fixtures + live Crossref /
                  OpenAlex identity check for the DOI (requires >=1 provider
                  to confirm; HTTP 429/404 treated as SKIP).
  --offline:      catalog checks + SYNTHETIC fixtures only (no network).

All synthetic fixtures use exact fractions and are labeled SYNTHETIC.
Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22104"
EXPECTED_TITLE = "Strong Monogamy Conjecture for Multiqubit Entanglement: The Four-Qubit Case"
EXPECTED_YEAR = 2014
DOI = "10.1103/physrevlett.113.110501"

PINNING_TERMS = [
    "theorem",
    "conjecture",
    "lemma",
    "definition",
    "hypothesis",
    "assumption",
    "model",
    "dataset",
    "metric",
    "bound",
    "tolerance",
    "inequality",
    "encoding",
    "weighting",
    "threshold",
    "refutation",
    "statement",
    "conventions",
    "proof system",
    "quantifier",
    "claim",
]

SUBJECT_TERMS = [
    "monogamy",
    "entanglement",
    "qubit",
    "multiqubit",
    "four-qubit",
]

checks_total = 0
checks_passed = 0


def check(label, ok, detail=""):
    global checks_total, checks_passed
    checks_total += 1
    if ok:
        checks_passed += 1
        print(f"PASS: {label}" + (f" ({detail})" if detail else ""))
    else:
        print(f"FAIL: {label}" + (f" ({detail})" if detail else ""))
    return ok


def repo_root():
    # .../submissions/solutions/FORM-22104/artifacts/<this file>
    return Path(__file__).resolve().parents[4]


def load_record():
    shard = repo_root() / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record found", rec is not None):
        return
    check("id matches", rec.get("id") == PROBLEM_ID, str(rec.get("id")))
    check("title matches", rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    check("publication_year is 2014", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("status is open", rec.get("status") == "open", str(rec.get("status")))
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22104",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    check("criteria demand formal proof / zero approximation",
          "Formal proof" in criteria and "Lean 4 / Coq" in criteria
          and "zero approximation" in criteria, criteria)
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys",
          set(ver.keys()) <= allowed_keys, f"keys={sorted(ver.keys())}")
    statement = rec.get("statement") or ""
    haystack = (statement + " " + criteria).lower()
    present_pinning = [t for t in PINNING_TERMS if t in haystack]
    check("statement+criteria name no pinning term", present_pinning == [],
          f"present={present_pinning}")
    present_subject = [t for t in SUBJECT_TERMS if t in haystack]
    check("statement+criteria name no subject term", present_subject == [],
          f"present={present_subject}")
    sources = rec.get("sources") or []
    src_url = (sources[0].get("url") if sources else "") or ""
    check("source URL is the DOI", src_url == f"https://doi.org/{DOI}", src_url)


def synthetic_fixtures():
    print("--- SYNTHETIC exact-fraction fixtures (labeled synthetic; not empirical data) ---")
    # 1) Opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    bar_low = Fraction(1, 2)
    bar_high = Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= bar_low, f"{score} >= {bar_low}")
    check("SYNTHETIC score 3/5 fails bar 7/10", score < bar_high, f"{score} < {bar_high}")
    # Controls: pass both / fail both.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= bar_low and Fraction(4, 5) >= bar_high)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < bar_low and Fraction(0) < bar_high)
    # 2) Target-blindness of the literal criterion: any proof present passes.
    def literal_criterion(proof_present):
        return bool(proof_present)
    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion(True) is True)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_criterion(True) is True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_criterion(False) is False)
    # 3) Rank flip across unstated weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, weights):
        return (weights[0] * pair[0] + weights[1] * pair[1]) / (weights[0] + weights[1])

    x_w91 = weighted(x, (Fraction(9), Fraction(1)))
    y_w91 = weighted(y, (Fraction(9), Fraction(1)))
    x_w19 = weighted(x, (Fraction(1), Fraction(9)))
    y_w19 = weighted(y, (Fraction(1), Fraction(9)))
    check("SYNTHETIC rank flip weighting (9,1): X=41/50 > Y=1/2",
          x_w91 == Fraction(41, 50) and y_w91 == Fraction(1, 2) and x_w91 > y_w91,
          f"X={x_w91} Y={y_w91}")
    check("SYNTHETIC rank flip weighting (1,9): X=9/50 < Y=1/2",
          x_w19 == Fraction(9, 50) and y_w19 == Fraction(1, 2) and x_w19 < y_w19,
          f"X={x_w19} Y={y_w19}")


def normalize_title(t):
    t = (t or "").strip().lower()
    t = t.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    t = re.sub(r"\s+", " ", t)
    return t.rstrip(".")


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science-audit/1.0 (mailto:noreply@example.com)",
                      "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_years(msg):
    years = []
    for key in ("published-print", "published-online", "issued", "created"):
        node = msg.get(key) or {}
        parts = node.get("date-parts") or []
        if parts and parts[0]:
            try:
                years.append(int(parts[0][0]))
            except (TypeError, ValueError):
                pass
    return years


def live_checks():
    print("--- Live source check (Crossref + OpenAlex) ---")
    confirmed = 0
    skipped = 0
    failed = 0
    expected_norm = normalize_title(EXPECTED_TITLE)

    # Crossref
    crossref_url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        payload = fetch_json(crossref_url)
        msg = payload.get("message") or {}
        titles = msg.get("title") or []
        got_title = titles[0] if titles else ""
        years = crossref_years(msg)
        title_ok = normalize_title(got_title) == expected_norm
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"Crossref: CONFIRMED title match, years={years}")
        elif title_ok and years and min(abs(y - EXPECTED_YEAR) for y in years) <= 1:
            confirmed += 1
            print(f"Crossref: CONFIRMED title match, years={years} "
                  f"(print/online off-by-one vs catalog {EXPECTED_YEAR}, noted)")
        else:
            failed += 1
            print(f"Crossref: FAILED title={got_title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"Crossref: FAILED (HTTP {e.code})")
    except Exception as e:  # network/parse errors count as failure to confirm
        failed += 1
        print(f"Crossref: FAILED ({type(e).__name__}: {e})")

    # OpenAlex
    openalex_url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        work = fetch_json(openalex_url)
        got_title = work.get("display_name") or work.get("title") or ""
        year = work.get("publication_year")
        work_id = work.get("id") or ""
        title_ok = normalize_title(got_title) == expected_norm
        if title_ok and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"OpenAlex: CONFIRMED title match, year={year}, id={work_id}")
        elif title_ok and isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1:
            confirmed += 1
            print(f"OpenAlex: CONFIRMED title match, year={year} "
                  f"(off-by-one vs catalog {EXPECTED_YEAR}, noted), id={work_id}")
        else:
            failed += 1
            print(f"OpenAlex: FAILED title={got_title!r} year={year} id={work_id}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"OpenAlex: FAILED (HTTP {e.code})")
    except Exception as e:
        failed += 1
        print(f"OpenAlex: FAILED ({type(e).__name__}: {e})")

    print(f"Live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live source confirmed by >=1 provider with 0 failures",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv[1:]
    print(f"Audit artifact for {PROBLEM_ID} (mode={'offline' if offline else 'live'})")
    catalog_checks()
    synthetic_fixtures()
    if not offline:
        live_checks()
    ok = checks_passed == checks_total and checks_total > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({checks_passed}/{checks_total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
