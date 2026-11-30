#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21476.

Catalog entry: "The zoo plot meets the swampland: mutual (in)consistency of
single-field inflation, string conjectures, and cosmological data" (2019,
DOI 10.1088/1361-6382/ab1d87), graded tier1_formal / exact_numeric_verifier
with verifier verifiers/pending/phys-21476.

This artifact demonstrates, from the catalog record itself, that the entry's
acceptance criteria pin no target: no theorem/conjecture statement, model,
dataset, metric, bound, tolerance, or proof encoding is named, so the literal
criteria are target-blind and admit opposite verdicts under unstated bars.

Modes:
  (default)  Live: verify the DOI's title+year via Crossref and OpenAlex
             (require >=1 provider to confirm; HTTP 429/404 counts as SKIP),
             plus all offline catalog checks and synthetic fixtures.
  --offline  No network: catalog checks + synthetic fixtures only.

All fixtures are SYNTHETIC exact-arithmetic demonstrations about the criteria
text; they make no claim about the source paper's physics.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; exits 1 on failure.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21476"
DOI = "10.1088/1361-6382/ab1d87"
EXPECTED_TITLE = (
    "The zoo plot meets the swampland: mutual (in)consistency of "
    "single-field inflation, string conjectures, and cosmological data"
)
EXPECTED_YEAR = 2019

REPO_ROOT = Path(__file__).resolve().parents[4]
SHARD_PATH = REPO_ROOT / "web" / "data" / "shards" / "physical-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
SUBJECT_TERMS = [
    "inflation", "swampland", "zoo plot", "cosmological", "string",
    "single-field", "single field",
]

CHECKS = []  # (name, ok, detail)


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def normalize_title(text):
    text = re.sub(r"<[^>]+>", "", text or "")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())


def load_record():
    data = json.loads(SHARD_PATH.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    print("== Catalog checks (from the PHYS-21476 record itself) ==")
    check("record found in physical-sciences shard", rec is not None)
    if rec is None:
        return
    v = rec.get("verification") or {}
    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier", str(v.get("adapter")))
    check("verifier is pending",
          v.get("verifier_repo") == "verifiers/pending/phys-21476",
          str(v.get("verifier_repo")))
    criteria = v.get("criteria", "")
    check("criteria demand a formal proof",
          "Formal proof" in criteria, criteria[:60] + "...")
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    extra = set(v.keys()) - allowed_keys
    check("verification object has zero pinning keys",
          not extra, f"keys={sorted(v.keys())}")
    statement = rec.get("statement", "")
    text = (statement + " " + criteria).lower()

    def present(terms):
        found = []
        for t in terms:
            if re.search(r"\b" + re.escape(t) + r"\b", text):
                found.append(t)
        return found

    pin = present(PINNING_TERMS)
    check("statement+criteria name no pinning term", not pin, f"present={pin}")
    subj = present(SUBJECT_TERMS)
    check("statement+criteria name no subject term", not subj, f"present={subj}")
    check("entry self-flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src == f"https://doi.org/{DOI}", src)
    check("publication_year is 2019", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))


def synthetic_fixtures():
    print("== SYNTHETIC exact-fraction fixtures (labeled synthetic; about the criteria text only) ==")
    # 1. Same exact score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= lenient)
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < strict)
    # 2. Controls: a high score passes both bars; zero fails both.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict)
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < lenient and Fraction(0) < strict)
    # 3. Target-blindness: the literal criterion only sees "a proof exists".
    def literal_verdict(proof_present):
        return bool(proof_present)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_verdict(True) == literal_verdict(True) is True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_verdict(False) is False)
    # 4. Rank flip under unstated weighting of two numeric components.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    xw1, yw1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    xw2, yw2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check("SYNTHETIC rank flip: weighting (9,1) ranks X above Y",
          xw1 == Fraction(41, 50) and yw1 == Fraction(1, 2) and xw1 > yw1,
          f"X={xw1} Y={yw1}")
    check("SYNTHETIC rank flip: weighting (1,9) ranks X below Y",
          xw2 == Fraction(9, 50) and yw2 == Fraction(1, 2) and xw2 < yw2,
          f"X={xw2} Y={yw2}")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    print("== Live source checks ==")
    confirmed = skipped = failed = 0
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = cr.get("title") or [""]
        years = set()
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (cr.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.add(dp[0][0])
        title_ok = normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        ok = title_ok and year_ok
        check("Crossref title+year match", ok,
              f"title={titles[0][:50]!r} years={sorted(years)}")
        confirmed += ok
        failed += not ok
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
            skipped += 1
        else:
            check("Crossref fetch", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:  # network error etc.
        print(f"[SKIP] Crossref unreachable: {e}")
        skipped += 1
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = normalize_title(oa.get("title") or oa.get("display_name") or "") == \
            normalize_title(EXPECTED_TITLE)
        year_ok = oa.get("publication_year") == EXPECTED_YEAR
        ok = title_ok and year_ok
        check("OpenAlex title+year match", ok,
              f"id={oa.get('id')} year={oa.get('publication_year')}")
        confirmed += ok
        failed += not ok
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
            skipped += 1
        else:
            check("OpenAlex fetch", False, f"HTTP {e.code}")
            failed += 1
    except Exception as e:
        print(f"[SKIP] OpenAlex unreachable: {e}")
        skipped += 1
    check("at least one provider confirmed the source", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv
    rec = load_record()
    catalog_checks(rec)
    synthetic_fixtures()
    if not offline:
        live_checks()
    failed = [c for c in CHECKS if not c[1]]
    total = len(CHECKS)
    passed = total - len(failed)
    if failed:
        print(f"OVERALL: FAIL ({passed}/{total} checks)")
        return 1
    print(f"OVERALL: PASS ({passed}/{total} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
