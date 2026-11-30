#!/usr/bin/env python3.12
"""Spec audit artifact for PHYS-21490 (Swampland Conjectures for strings and membranes).

Catalog entry under audit: tier1_formal / exact_numeric_verifier, criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero
approximation, submitted via reproducible PR.", verifier
verifiers/pending/phys-21490, boilerplate statement.

The audit is about the catalog ENTRY, not the source paper: the paper is a
genuine physics paper about named conjectures. The entry pins no statement,
definitions/conventions, proof system/encoding, or numeric target, so the
literal criteria are target-blind and admit opposite verdicts under unstated
bars. This artifact demonstrates that with labeled SYNTHETIC exact-fraction
fixtures (no real benchmark data is used anywhere below).

Modes:
  (default)  live Crossref/OpenAlex identity check for the DOI + offline checks
  --offline  offline checks only (catalog + synthetic fixtures)

Requires >= 1 live provider to confirm title+year; HTTP 429/404/network
errors are treated as SKIP. Prints "OVERALL: PASS" and exits 0 on success.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21490"
DOI = "10.1007/jhep02(2021)006"
EXPECTED_TITLE = "Swampland Conjectures for strings and membranes"
EXPECTED_YEAR = 2021
SHARD = "web/data/shards/physical-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
    "model", "dataset", "metric", "bound", "tolerance", "inequality",
    "encoding", "weighting", "threshold", "refutation", "statement",
    "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = [
    "swampland", "string", "membrane", "weak gravity", "axion",
    "field range", "moduli", "gauge coupling", "black hole", "inflation",
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", (t or "").lower())).strip()


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / SHARD
        if cand.exists():
            return cand
    return None


def catalog_checks():
    shard = find_shard()
    check("catalog shard located", shard is not None, str(shard))
    if shard is None:
        return
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record present", rec is not None)
    if rec is None:
        return
    check("record title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("record year matches", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/phys-21490",
          str(ver.get("verifier_repo")))
    check("verification object has zero pinning keys",
          set(ver) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(ver)}")
    check("criteria demand formal proof",
          "Formal proof" in (ver.get("criteria") or ""), ver.get("criteria", ""))
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", subj == [], f"present={subj}")
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))


def synthetic_checks():
    # All fixtures below are SYNTHETIC: invented exact fractions used only to
    # show that the literal criteria admit opposite verdicts under unstated bars.
    print("--- SYNTHETIC exact-fraction fixtures (invented; not real data) ---")
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= lenient)
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)", score < strict)
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < lenient and Fraction(0) < strict)

    def literal_criterion(proof):
        # Literal reading: any formal proof in a named system satisfies it.
        return bool(proof.get("exists")) and proof.get("system") in {"Lean 4", "Coq"}

    intended = {"exists": True, "system": "Lean 4", "target": "the intended conjecture"}
    unrelated = {"exists": True, "system": "Lean 4", "target": "an unrelated lemma"}
    none_proof = {"exists": False, "system": None, "target": None}
    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion(intended))
    check("SYNTHETIC unrelated-lemma proof passes identically (target-blind)",
          literal_criterion(unrelated) == literal_criterion(intended))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(none_proof))

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    x1, y1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    x2, y2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check("SYNTHETIC rank X>Y under weighting (9,1)", x1 > y1, f"{x1} > {y1}")
    check("SYNTHETIC rank X<Y under weighting (1,9) (rank flip)", x2 < y2, f"{x2} < {y2}")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(DOI, safe='')}")
        msg = cr.get("message", {})
        titles = msg.get("title") or []
        years = set()
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.add(dp[0][0])
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("Crossref confirms title+year", True, f"years={sorted(years)}")
        else:
            failed += 1
            check("Crossref confirms title+year", False,
                  f"title_ok={title_ok} years={sorted(years)}")
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as e:
        skipped += 1
        print(f"[SKIP] Crossref ({e})")
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/doi:{urllib.parse.quote(DOI, safe='')}")
        title_ok = norm_title(oa.get("title") or oa.get("display_name")) == norm_title(EXPECTED_TITLE)
        year_ok = oa.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            check("OpenAlex confirms title+year", True, f"id={oa.get('id')}")
        else:
            failed += 1
            check("OpenAlex confirms title+year", False,
                  f"title_ok={title_ok} year={oa.get('publication_year')}")
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as e:
        skipped += 1
        print(f"[SKIP] OpenAlex ({e})")
    check("at least one live provider confirms identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline_only = "--offline" in sys.argv[1:]
    if not offline_only:
        live_checks()
    catalog_checks()
    synthetic_checks()
    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
