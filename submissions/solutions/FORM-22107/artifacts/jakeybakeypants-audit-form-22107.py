#!/usr/bin/env python3
"""Spec audit artifact for FORM-22107 (Python 3.12 stdlib only).

Catalog entry FORM-22107 grades "A conjecture on Whittaker-Fourier
coefficients of cusp forms" (2013, DOI 10.1016/j.jnt.2013.10.003) as
tier1_formal / exact_numeric_verifier with verifier
verifiers/pending/form-22107. The audit makes no claim about the source
paper (a genuine mathematics paper about a named conjecture); the loophole
is that the catalog entry pins no statement, definitions/conventions,
proof system/encoding, or numeric target, so the literal criteria are
target-blind and yield opposite verdicts under unstated bars.

Live mode (default): verify the source paper's identity (title + year)
via the Crossref and OpenAlex APIs. A provider returning HTTP 429 or 404
is treated as SKIP; at least one provider must confirm.

Offline mode (--offline): verify the catalog record directly from
web/data/shards/formal-sciences.json and prove the verdict flips with
labeled SYNTHETIC exact-fraction fixtures.

Prints "OVERALL: PASS" and exits 0 on success; exits 1 on failure.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.jnt.2013.10.003"
EXPECTED_TITLE = "A conjecture on Whittaker-Fourier coefficients of cusp forms"
EXPECTED_YEAR = 2013
PROBLEM_ID = "FORM-22107"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def normalize_title(t):
    return " ".join(
        "".join(c if c.isalnum() or c.isspace() else " " for c in t.lower()).split()
    )


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0"}
    )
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
        title = " ".join(msg.get("title", []))
        years = []
        for key in ("issued", "published", "published-print", "published-online",
                    "created", "indexed"):
            for dp in (msg.get(key) or {}).get("date-parts") or []:
                if dp and dp[0]:
                    years.append(int(dp[0]))
        ok = (normalize_title(title) == normalize_title(EXPECTED_TITLE)
              and EXPECTED_YEAR in years)
        check("crossref title match", normalize_title(title) == normalize_title(EXPECTED_TITLE), title)
        check("crossref year match", EXPECTED_YEAR in years, f"years={years}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] crossref returned HTTP {e.code}")
        else:
            failed += 1
            check("crossref request", False, f"HTTP {e.code}")
    except Exception as e:  # network error
        skipped += 1
        print(f"[SKIP] crossref unavailable: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or ""
        year = data.get("publication_year")
        ok = (normalize_title(title) == normalize_title(EXPECTED_TITLE)
              and year == EXPECTED_YEAR)
        check("openalex title match", normalize_title(title) == normalize_title(EXPECTED_TITLE), title)
        check("openalex year match", year == EXPECTED_YEAR, f"year={year}")
        if ok:
            confirmed += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] openalex returned HTTP {e.code}")
        else:
            failed += 1
            check("openalex request", False, f"HTTP {e.code}")
    except Exception as e:  # network error
        skipped += 1
        print(f"[SKIP] openalex unavailable: {e}")

    print(f"live providers: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms identity", confirmed >= 1)
    check("no provider contradicts identity", failed == 0)


def load_record():
    repo_root = Path(__file__).resolve().parents[4]
    shard = repo_root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    check("catalog record present", rec is not None)
    if rec is None:
        return
    check("title matches source paper",
          normalize_title(rec.get("title") or "") == normalize_title(EXPECTED_TITLE),
          str(rec.get("title")))
    check("publication_year is 2013", rec.get("publication_year") == EXPECTED_YEAR)
    srcs = [s.get("url", "") for s in rec.get("sources", [])]
    check("source URL is the DOI", any(DOI in u for u in srcs), str(srcs))
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/form-22107",
          str(ver.get("verifier_repo")))
    check("entry self-flags spec_audit", rec.get("spec_audit") == "community_audit_needed")
    pinning_keys = {"theorem", "statement_text", "bound", "tolerance", "dataset",
                    "metric", "encoding", "proof_system", "weighting", "threshold"}
    check("verification object has zero pinning keys",
          pinning_keys.isdisjoint(ver.keys()), f"keys={sorted(ver.keys())}")
    statement = rec.get("statement", "")
    criteria = ver.get("criteria", "")
    check("statement is boilerplate (no subject terms)",
          "Peer-reviewed open frontier" in statement
          and not any(t in statement.lower() for t in
                      ("whittaker", "fourier", "cusp form", "coefficient")))
    pinning_terms = ("theorem", "conjecture", "lemma", "definition", "hypothesis",
                     "assumption", "model", "dataset", "metric", "bound",
                     "tolerance", "inequality", "encoding", "weighting",
                     "threshold", "refutation", "conventions", "proof system",
                     "quantifier", "claim")
    hay = (statement + " " + criteria).lower()
    present = [t for t in pinning_terms if t in hay]
    check("statement+criteria name no pinning term", present == [], f"present={present}")


def synthetic_fixtures():
    print("SYNTHETIC fixtures (labeled synthetic; exact fractions):")
    # Unstated pass bar: one score, opposite verdicts.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # Target-blindness: the literal criterion accepts any formal proof.
    def literal_verdict(proof_target):
        return proof_target is not None
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_verdict("unrelated-lemma"))
    check("SYNTHETIC intended-target proof passes identically",
          literal_verdict("intended-target") == literal_verdict("unrelated-lemma"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_verdict(None))
    # Unstated metric weighting flips the ranking.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])
    check("SYNTHETIC weighting (9,1): X=41/50 > Y=1/2",
          weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC weighting (1,9): X=9/50 < Y=1/2",
          weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="catalog + synthetic checks only, no network")
    args = parser.parse_args()
    if args.offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        live_checks()
        catalog_checks()
        synthetic_fixtures()
    total = len(CHECKS)
    passed = sum(1 for _, ok in CHECKS if ok)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
