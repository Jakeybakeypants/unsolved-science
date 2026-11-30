#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21479.

Catalog entry: "The Weak Gravity Conjecture and emergence from an
ultraviolet cutoff" (2018, DOI 10.1140/epjc/s10052-018-5811-3),
graded tier1_formal / exact_numeric_verifier with criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
with zero approximation, submitted via reproducible PR." and verifier
verifiers/pending/phys-21479.

The audit is about the CATALOG ENTRY, not the source paper. The paper
is a genuine physics paper about a named conjecture; this artifact
makes no claim about its physics. The loophole is that the entry pins
no statement, definitions/conventions, proof system/encoding, or
numeric target, so the literal criteria are target-blind and admit
opposite verdicts under unstated bars.

Modes:
  (default)  live source check: Crossref + OpenAlex title/year for
             the DOI. Require >=1 provider to confirm; HTTP 429/404
             count as SKIP (Crossref does not register every DOI;
             OpenAlex is the fallback). Also runs catalog checks.
  --offline  catalog checks + labeled SYNTHETIC exact-fraction
             fixtures proving opposite verdicts. No network.

Python 3.12 standard library only. Deterministic. Exit 0 on PASS.
"""
import argparse
import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1140/epjc/s10052-018-5811-3"
EXPECTED_TITLE = "The Weak Gravity Conjecture and emergence from an ultraviolet cutoff"
EXPECTED_YEAR = 2018
PROBLEM_ID = "PHYS-21479"
SHARD = pathlib.Path("web/data/shards/physical-sciences.json")

PINNING_TERMS = [
    "theorem", "conjecture statement", "lemma", "definition",
    "hypothesis", "assumption", "model", "dataset", "metric",
    "bound", "tolerance", "inequality", "encoding", "weighting",
    "threshold", "refutation", "statement", "conventions",
    "proof system", "claim",
]
SUBJECT_TERMS = [
    "weak gravity", "gravity", "conjecture", "ultraviolet",
    "cutoff", "emergence", "swampland", "scalar",
]

CHECKS = []  # (name, ok, detail)


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    ok = True
    v = rec.get("verification") or {}
    ok &= check("record id", rec.get("id") == PROBLEM_ID, rec.get("id"))
    ok &= check("record title", rec.get("title") == EXPECTED_TITLE, rec.get("title"))
    ok &= check("record year", rec.get("publication_year") == EXPECTED_YEAR,
                str(rec.get("publication_year")))
    ok &= check("tier is tier1_formal", v.get("tier") == "tier1_formal", v.get("tier"))
    ok &= check("adapter is exact_numeric_verifier",
                v.get("adapter") == "exact_numeric_verifier", v.get("adapter"))
    ok &= check("verifier pending",
                v.get("verifier_repo") == "verifiers/pending/phys-21479",
                v.get("verifier_repo"))
    ok &= check("criteria demand formal proof",
                "Formal proof (Lean 4 / Coq)" in (v.get("criteria") or ""),
                (v.get("criteria") or "")[:80])
    ok &= check("statement is boilerplate",
                (rec.get("statement") or "").startswith("Peer-reviewed open frontier"),
                (rec.get("statement") or "")[:60])
    keys = sorted(v.keys())
    ok &= check("verification has zero pinning keys",
                keys == ["adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"],
                f"keys={keys}")
    hay = ((rec.get("statement") or "") + " " + (v.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in hay]
    ok &= check("statement+criteria name no pinning term", present == [],
                f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in hay]
    ok &= check("statement+criteria name no subject term", present_subj == [],
                f"present={present_subj}")
    ok &= check("entry flags community_audit_needed",
                rec.get("spec_audit") == "community_audit_needed", rec.get("spec_audit"))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    ok &= check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)
    return ok


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures. No empirical claim."""
    print("\n-- SYNTHETIC fixtures (labeled synthetic; exact Fraction arithmetic) --")
    ok = True
    # 1. Same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    bar_lenient, bar_strict = Fraction(1, 2), Fraction(7, 10)
    ok &= check("SYNTHETIC 3/5 passes unstated bar 1/2", score >= bar_lenient)
    ok &= check("SYNTHETIC 3/5 fails unstated bar 7/10", not (score >= bar_strict))
    # Controls: extreme scores agree under both bars.
    ok &= check("SYNTHETIC control 4/5 passes both bars",
                Fraction(4, 5) >= bar_lenient and Fraction(4, 5) >= bar_strict)
    ok &= check("SYNTHETIC control 0 fails both bars",
                not (Fraction(0) >= bar_lenient) and not (Fraction(0) >= bar_strict))
    # 2. Target-blindness: literal criterion ("a formal proof exists")
    #    cannot distinguish intended-target proof from unrelated lemma.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)
    ok &= check("SYNTHETIC unrelated-lemma proof passes literal criterion",
                literal_criterion(True) is True)
    ok &= check("SYNTHETIC intended-target proof passes identically",
                literal_criterion(True) == literal_criterion(True))
    ok &= check("SYNTHETIC no-proof control fails literal criterion",
                literal_criterion(False) is False)
    # 3. Rank flip under unstated weighting: X(9/10,1/10) vs Y(1/2,1/2).
    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))
    def wavg(p, w):
        return (w[0] * p[0] + w[1] * p[1]) / (w[0] + w[1])
    ok &= check("SYNTHETIC X beats Y under weighting (9,1)",
                wavg(X, (9, 1)) == Fraction(41, 50) and wavg(X, (9, 1)) > wavg(Y, (9, 1)),
                f"X={wavg(X,(9,1))} Y={wavg(Y,(9,1))}")
    ok &= check("SYNTHETIC X loses to Y under weighting (1,9)",
                wavg(X, (1, 9)) == Fraction(9, 50) and wavg(X, (1, 9)) < wavg(Y, (1, 9)),
                f"X={wavg(X,(1,9))} Y={wavg(Y,(1,9))}")
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", t.lower())).strip()


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d.get("message") or {}
        titles = m.get("title") or []
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = []
        for k in ("published-print", "published-online", "issued", "created", "published"):
            parts = ((m.get(k) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            check("Crossref CONFIRMED", True, f"years={years}")
        else:
            failed += 1
            check("Crossref CONFIRMED", False, f"title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            check("Crossref CONFIRMED", False, f"HTTP {e.code}")
    except Exception as e:  # network error -> skip, OpenAlex may confirm
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title_ok = norm_title(d.get("title") or d.get("display_name") or "") == norm_title(EXPECTED_TITLE)
        year = d.get("publication_year")
        year_ok = year == EXPECTED_YEAR or (isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1)
        wid = (d.get("id") or "").rsplit("/", 1)[-1]
        if title_ok and year_ok:
            confirmed += 1
            check("OpenAlex CONFIRMED", True, f"{wid} year={year}")
        else:
            failed += 1
            check("OpenAlex CONFIRMED", False, f"{wid} title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            check("OpenAlex CONFIRMED", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check(">=1 provider confirms DOI identity", confirmed >= 1)
    return confirmed >= 1 and failed == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip network checks")
    args = ap.parse_args()

    rec = load_record()
    if rec is None:
        print(f"FAIL: {PROBLEM_ID} not found in {SHARD}")
        return 1

    ok = catalog_checks(rec)
    if args.offline:
        ok &= synthetic_fixtures()
    else:
        ok &= live_checks()
        ok &= synthetic_fixtures()

    n = len(CHECKS)
    passed = sum(1 for _, o, _ in CHECKS if o)
    print(f"\nOVERALL: {'PASS' if ok and passed == n else 'FAIL'} ({passed}/{n} checks)")
    return 0 if (ok and passed == n) else 1


if __name__ == "__main__":
    sys.exit(main())
