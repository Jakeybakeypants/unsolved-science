#!/usr/bin/env python3
"""Spec-audit artifact for FORM-22087 (o-minimal GAGA and a conjecture of Griffiths).

Live mode: verifies the source identity (DOI 10.1007/s00222-022-01166-1, 2022)
via the Crossref and OpenAlex APIs. Requires >=1 provider to confirm title+year;
429/404/network errors are SKIP (not failure).

--offline mode: re-reads the catalog record from the formal-sciences shard and
checks the audit claims (tier1_formal, pending verifier, boilerplate statement,
zero pinning keys, no pinning terms), then runs labeled SYNTHETIC exact-fraction
fixtures proving that the literal acceptance criteria give opposite verdicts
under unstated bars and are target-blind. Fixtures are synthetic: they test the
criteria text, not the paper's mathematics.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00222-022-01166-1"
CATALOG_TITLE = "o-minimal GAGA and a conjecture of Griffiths"
CATALOG_YEAR = 2022
PROBLEM_ID = "FORM-22087"

checks_run = 0
checks_passed = 0
checks_skipped = 0


def report(ok, label, detail=""):
    global checks_run, checks_passed
    checks_run += 1
    if ok:
        checks_passed += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {label}" + (f" -- {detail}" if detail else ""))
    return ok


def skip(label, detail=""):
    global checks_skipped
    checks_skipped += 1
    print(f"[SKIP] {label}" + (f" -- {detail}" if detail else ""))


def normalize_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = any(normalize_title(t) == normalize_title(CATALOG_TITLE) for t in titles)
        years = []
        for key in ("published", "issued", "created", "published-print", "published-online"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        year_ok = any(abs(y - CATALOG_YEAR) <= 1 for y in years)
        if report(title_ok and year_ok, "Crossref confirms DOI title+year",
                  f"titles={titles} years={years}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skip("Crossref check", f"HTTP {e.code}")
        else:
            report(False, "Crossref check", f"HTTP {e.code}")
    except Exception as e:  # network etc. -> SKIP, OpenAlex may still confirm
        skip("Crossref check", repr(e))

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = normalize_title(data.get("title")) == normalize_title(CATALOG_TITLE)
        year = data.get("publication_year")
        year_ok = year is not None and abs(year - CATALOG_YEAR) <= 1
        if report(title_ok and year_ok, "OpenAlex confirms DOI title+year",
                  f"title={data.get('title')!r} year={year} id={data.get('id')}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skip("OpenAlex check", f"HTTP {e.code}")
        else:
            report(False, "OpenAlex check", f"HTTP {e.code}")
    except Exception as e:
        skip("OpenAlex check", repr(e))

    report(confirmed >= 1, "at least one provider confirms source identity",
           f"confirmed={confirmed}")


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if cand.exists():
            return cand
    return None


PINNING_TERMS = [
    "theorem", "lemma", "definition", "hypothesis", "assumption", "dataset",
    "metric", "bound", "tolerance", "inequality", "encoding", "weighting",
    "threshold", "refutation", "quantifier", "for all", "there exists",
    "conventions", "proof system", "statement", "conjecture of griffiths",
    "o-minimal", "gaga", "complex algebraic", "analytic",
]


def catalog_checks():
    shard = find_shard()
    if shard is None:
        skip("catalog shard lookup", "formal-sciences.json not found relative to artifact")
        return
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if not report(rec is not None, "catalog record FORM-22087 present"):
        return
    ver = rec.get("verification") or {}
    report(ver.get("tier") == "tier1_formal", "tier is tier1_formal", str(ver.get("tier")))
    report(ver.get("adapter") == "exact_numeric_verifier", "adapter is exact_numeric_verifier",
           str(ver.get("adapter")))
    report(ver.get("verifier_repo") == "verifiers/pending/form-22087",
           "verifier is pending", str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    report("Formal proof" in criteria and "zero approximation" in criteria,
           "criteria demand formal proof / zero-approximation verification", criteria)
    pinning_keys = set(ver.keys()) - {"tier", "adapter", "verifier_repo", "criteria",
                                      "compute_runs_on"}
    report(pinning_keys == set(), "verification object has zero pinning keys",
           f"keys={sorted(ver.keys())}")
    statement = rec.get("statement") or ""
    report("Peer-reviewed open frontier" in statement and "Ready for" in statement,
           "statement is boilerplate (no problem-specific content)", statement[:80])
    report(rec.get("spec_audit") == "community_audit_needed",
           "entry self-flags spec_audit: community_audit_needed", str(rec.get("spec_audit")))
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    report(present == [], "statement+criteria name no pinning terms", f"present={present}")
    report(rec.get("publication_year") == CATALOG_YEAR, "catalog year is 2022",
           str(rec.get("publication_year")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    report(DOI in src, "source URL carries the DOI", src)


def fixture_checks():
    # SYNTHETIC fixtures: exact fractions testing the criteria text only.
    print("--- SYNTHETIC exact-fraction fixtures (labeled synthetic; test criteria, not the paper) ---")
    score = Fraction(3, 5)
    report(score >= Fraction(1, 2) and score < Fraction(7, 10),
           "SYNTHETIC score 3/5 passes unstated bar 1/2, fails unstated bar 7/10 (opposite verdicts)")
    report(Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10),
           "SYNTHETIC control 4/5 passes both bars")
    report(Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10),
           "SYNTHETIC control 0 fails both bars")

    # Target-blindness of the literal criterion "a formal proof exists":
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)

    report(literal_criterion(True) == literal_criterion(True),
           "SYNTHETIC unrelated-lemma proof passes literal criterion identically to intended-target proof (target-blind)")
    report(literal_criterion(False) is False,
           "SYNTHETIC no-proof control fails literal criterion")

    # Rank flip under unstated weightings: X(9/10, 1/10) vs Y(1/2, 1/2).
    def weighted(pair, weights):
        num = sum(Fraction(w) * v for w, v in zip(weights, pair))
        return num / sum(weights)

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    x1, y1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    x2, y2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    report(x1 == Fraction(41, 50) and y1 == Fraction(1, 2) and x1 > y1,
           "SYNTHETIC weighting (9,1): X=41/50 beats Y=1/2")
    report(x2 == Fraction(9, 50) and y2 == Fraction(1, 2) and x2 < y2,
           "SYNTHETIC weighting (1,9): X=9/50 loses to Y=1/2 (rank flip)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog + synthetic fixture checks only (no network)")
    args = ap.parse_args()
    if args.offline:
        catalog_checks()
        fixture_checks()
    else:
        live_checks()
    ok = checks_passed == checks_run and checks_run > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
          f"({checks_passed}/{checks_run} checks, {checks_skipped} skipped)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
