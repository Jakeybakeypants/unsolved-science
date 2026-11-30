#!/usr/bin/env python3.12
"""Spec audit artifact for PHYS-20789 (Unsolved Science).

Catalog entry PHYS-20789 grades "Fungi in the Marine Environment: Open
Questions and Unsolved Problems" (2019, DOI 10.1128/mbio.01189-18) as
tier1_formal / exact_numeric_verifier, demanding a formal proof (Lean 4 /
Coq) or exact numeric verification, but the entry names no theorem,
conjecture, bound, tolerance, dataset, or metric, and its verifier is
still pending. This artifact makes no claim about marine fungi; it only
(1) verifies the source identity live via Crossref/OpenAlex, and
(2) demonstrates, with labeled SYNTHETIC fixtures, that the acceptance
criteria as written admit opposite verdicts under unstated bars and are
target-blind.

Usage:
  python3.12 jakeybakeypants-audit-phys-20789.py           # live + offline
  python3.12 jakeybakeypants-audit-phys-20789.py --offline # offline only
Python 3.12 standard library only. Deterministic.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1128/mbio.01189-18"
EXPECTED_TITLE_TERMS = ("fungi", "marine")
EXPECTED_YEAR = 2019
PROBLEM_ID = "PHYS-20789"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    print("== Live source check (Crossref + OpenAlex) ==")
    confirmed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = " ".join(msg.get("title", [])).lower()
        year = None
        for key in ("published-print", "published-online", "published"):
            parts = msg.get(key, {}).get("date-parts", [])
            if parts and parts[0]:
                year = parts[0][0]
                break
        title_ok = all(term in title for term in EXPECTED_TITLE_TERMS)
        year_ok = year == EXPECTED_YEAR
        if check("Crossref title match", title_ok, title[:80]) and check(
            "Crossref year match", year_ok, f"year={year}"
        ):
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] Crossref HTTP {e.code} (treated as skip)")
    except Exception as e:  # network errors are skips, not failures
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = (data.get("title") or data.get("display_name") or "").lower()
        year = data.get("publication_year")
        title_ok = all(term in title for term in EXPECTED_TITLE_TERMS)
        year_ok = year == EXPECTED_YEAR
        if check("OpenAlex title match", title_ok, title[:80]) and check(
            "OpenAlex year match", year_ok, f"year={year} id={data.get('id')}"
        ):
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] OpenAlex HTTP {e.code} (treated as skip)")
    except Exception as e:
        print(f"[SKIP] OpenAlex error: {e}")

    check("At least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed}")


def find_record():
    root = Path(__file__).resolve().parents[4]  # repo root
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    print("== Catalog record checks (from the entry itself) ==")
    rec = find_record()
    if not check("Record found in physical-sciences shard", rec is not None):
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check("Tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("Adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("Verifier is pending (not implemented)",
          ver.get("verifier_repo") == "verifiers/pending/phys-20789",
          str(ver.get("verifier_repo")))
    check("Statement is boilerplate frontier text",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    check("Criteria demand formal proof / zero-approximation numeric check",
          "Formal proof" in criteria and "zero approximation" in criteria)

    pinning_keys = {"theorem", "conjecture", "hypothesis", "bound", "tolerance",
                    "dataset", "metric", "target", "statement_of_claim",
                    "proof_system", "encoding", "threshold", "pass_bar"}
    present = pinning_keys & set(ver.keys())
    check("Verification object has zero pinning keys", not present, f"present={present}")

    pinning_terms = ["theorem", "conjecture", "lemma", "hypothesis", "definition",
                     "assumption", "bound", "inequality", "tolerance", "dataset",
                     "metric", "encoding", "refutation", "scaling law"]
    text = (statement + " " + criteria).lower()
    named = [t for t in pinning_terms if t in text]
    check("Statement+criteria name no pinning term", not named, f"named={named}")


def synthetic_fixtures():
    print("== SYNTHETIC fixtures (labeled synthetic; exact fractions) ==")
    print("These fixtures are invented to test the acceptance criteria's logic;")
    print("they are not data about marine fungi or any real submission.")

    # Fixture 1: unstated pass bar -> opposite verdicts for the same score.
    score = Fraction(3, 5)
    lenient_bar = Fraction(1, 2)
    strict_bar = Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= lenient_bar)
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)", score < strict_bar)
    control_high = Fraction(4, 5)
    check("SYNTHETIC control 4/5 passes both bars",
          control_high >= lenient_bar and control_high >= strict_bar)
    control_zero = Fraction(0)
    check("SYNTHETIC control 0 fails both bars",
          control_zero < lenient_bar and control_zero < strict_bar)

    # Fixture 2: target-blindness. The literal criterion ("a formal proof
    # exists") cannot distinguish a proof of the intended target from a
    # proof of an unrelated lemma, because no target is named.
    def literal_criterion(proof_target):
        # Criterion as written only asks that *a* formal proof be supplied.
        return proof_target is not None

    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion("intended target"))
    check("SYNTHETIC unrelated-lemma proof also passes (target-blind)",
          literal_criterion("unrelated lemma"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(None))

    # Fixture 3: rank flip under unstated weighting. Two synthetic
    # submissions scored on two unnamed components flip order when the
    # (unstated) weighting changes.
    x = (Fraction(9), Fraction(1))   # SYNTHETIC submission X
    y = (Fraction(5), Fraction(5))   # SYNTHETIC submission Y

    def weighted(pair, w1, w2):
        return pair[0] * w1 + pair[1] * w2

    x_a = weighted(x, Fraction(9), Fraction(1))  # 82
    y_a = weighted(y, Fraction(9), Fraction(1))  # 50
    x_b = weighted(x, Fraction(1), Fraction(9))  # 18
    y_b = weighted(y, Fraction(1), Fraction(9))  # 50
    check("SYNTHETIC weighting A ranks X above Y (82 > 50)", x_a > y_a,
          f"X={x_a} Y={y_a}")
    check("SYNTHETIC weighting B ranks X below Y (18 < 50) -- rank flip",
          x_b < y_b, f"X={x_b} Y={y_b}")


def main():
    offline = "--offline" in sys.argv[1:]
    if not offline:
        live_check()
    catalog_checks()
    synthetic_fixtures()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks: {FAILURES})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
