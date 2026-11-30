#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22084 (Unsolved Science).

FORM-22084 = "Onsager's Conjecture Almost Everywhere in Time" (2015,
DOI 10.1007/s00220-014-2262-z), graded tier1_formal / exact_numeric_verifier
with verifier verifiers/pending/form-22084.

This artifact does two things:
  1. Catalog checks (offline): reads the FORM-22084 record from
     web/data/shards/formal-sciences.json and verifies that the entry is
     tier1_formal with a pending verifier, a boilerplate statement, zero
     pinning keys in the verification object, and no pinning terms in
     statement+criteria.
  2. Live source check (default mode): verifies the paper's identity
     (title + publication year) via Crossref and OpenAlex. Requires at
     least one provider to CONFIRM; HTTP 429/404 are treated as SKIP.

The offline mode additionally runs labeled SYNTHETIC exact-fraction
fixtures demonstrating that the catalog entry's literal criteria admit
opposite verdicts under different unstated bars, and are target-blind
(an unrelated-lemma proof passes identically to an intended-target proof).

Python 3.12 standard library only. Exit 0 and print OVERALL: PASS on success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22084"
DOI = "10.1007/s00220-014-2262-z"
EXPECTED_TITLE = "Onsager\u2019s Conjecture Almost Everywhere in Time"
EXPECTED_YEAR = 2015

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
SUBJECT_TERMS = [
    "onsager", "euler", "turbulence", "energy conservation",
    "weak solution", "convex integration",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def find_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = find_record()
    if not check("catalog record FORM-22084 exists", rec is not None):
        return
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending (unimplemented)",
          str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    check("entry flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("statement is boilerplate (Peer-reviewed open frontier)",
          str(rec.get("statement", "")).startswith("Peer-reviewed open frontier"))
    pinning_keys = set(ver) - {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys", not pinning_keys,
          f"extra keys: {sorted(pinning_keys)}")
    text = (str(rec.get("statement", "")) + " " + str(ver.get("criteria", ""))).lower()
    present = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning terms", not present, f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject terms", not present_subj,
          f"present={present_subj}")
    check("criteria demand formal proof or exact numeric verification",
          "formal proof" in str(ver.get("criteria", "")).lower()
          and "exact" in str(ver.get("criteria", "")).lower())
    check("source URL is the expected DOI",
          (rec.get("sources") or [{}])[0].get("url") == f"https://doi.org/{DOI}",
          str((rec.get("sources") or [{}])[0].get("url")))
    check("publication year is 2015", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))


def synthetic_fixtures():
    print("-- SYNTHETIC exact-fraction fixtures (illustrative arithmetic only) --")
    # Opposite verdicts under unstated bars: same exact score, two bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    # Controls.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # Target-blindness: the literal criterion is "a formal proof exists".
    # Nothing in the entry ties the proof to a pinned statement, so an
    # unrelated-lemma proof and an intended-target proof are indistinguishable.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion(True))
    check("SYNTHETIC intended-target proof passes literal criterion identically",
          literal_criterion(True) == literal_criterion(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(False))
    # Rank flip across unstated weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    def wavg(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])
    w1, w2 = (9, 1), (1, 9)
    check("SYNTHETIC X beats Y under weighting (9,1): 41/50 > 1/2",
          wavg(x, w1) == Fraction(41, 50) and wavg(x, w1) > wavg(y, w1))
    check("SYNTHETIC X loses to Y under weighting (1,9): 9/50 < 1/2",
          wavg(x, w2) == Fraction(9, 50) and wavg(x, w2) < wavg(y, w2))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    t = re.sub(r"<[^>]+>", "", t or "")
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\s+", " ", t).strip().lower()


def live_checks():
    confirmed = skipped = failed = 0
    expected = norm_title(EXPECTED_TITLE)
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}").get("message", {})
        title = norm_title((msg.get("title") or [""])[0])
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        ok = title == expected and EXPECTED_YEAR in years
        print(f"Crossref: title_match={title == expected} years={years} -> "
              f"{'CONFIRMED' if ok else 'MISMATCH'}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"Crossref: HTTP {e.code} -> SKIP")
            skipped += 1
        else:
            print(f"Crossref: HTTP {e.code} -> FAILED")
            failed += 1
    except Exception as e:  # noqa: BLE001
        print(f"Crossref: error {e} -> SKIP")
        skipped += 1
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = norm_title(work.get("title") or work.get("display_name") or "")
        year = work.get("publication_year")
        ok = title == expected and year == EXPECTED_YEAR
        print(f"OpenAlex ({work.get('id')}): title_match={title == expected} "
              f"year={year} -> {'CONFIRMED' if ok else 'MISMATCH'}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"OpenAlex: HTTP {e.code} -> SKIP")
            skipped += 1
        else:
            print(f"OpenAlex: HTTP {e.code} -> FAILED")
            failed += 1
    except Exception as e:  # noqa: BLE001
        print(f"OpenAlex: error {e} -> SKIP")
        skipped += 1
    print(f"live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms paper identity", confirmed >= 1)
    check("no provider contradicts paper identity", failed == 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="skip live Crossref/OpenAlex checks")
    args = ap.parse_args()
    catalog_checks()
    synthetic_fixtures()
    if not args.offline:
        live_checks()
    total = len(RESULTS)
    passed = sum(RESULTS)
    ok = passed == total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
