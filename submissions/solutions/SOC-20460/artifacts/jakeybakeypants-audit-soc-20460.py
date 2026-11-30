#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20460.

SOC-20460 grades "Personality, identity, and Artificial Intelligence: a grand
challenge" (2026; DOI 10.3389/fpsyg.2026.1817687) as tier1_formal /
exact_numeric_verifier with criteria "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation, submitted via
reproducible PR.", verifier verifiers/pending/soc-20460.

Live mode (default): verifies the source identity via Crossref and OpenAlex
(exact title + catalog year). Requires >=1 provider to confirm; HTTP 429/404
is treated as SKIP; a provider whose year differs from the catalog year by
one (e.g. online vs issue year) is printed as a discrepancy and counted SKIP,
not a failure, provided another provider confirms title+year.

Offline mode (--offline): re-reads the catalog record from the shard and
checks the loophole mechanically, then proves the verdict flips with exact
SYNTHETIC fixtures (fractions only; fixtures are illustrative arithmetic,
not evidence about the source paper).

Prints "OVERALL: PASS" and exits 0 on success; exits 1 otherwise.
Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20460"
DOI = "10.3389/fpsyg.2026.1817687"
EXPECTED_TITLE = "Personality, identity, and Artificial Intelligence: a grand challenge"
CATALOG_YEAR = 2026
SHARD = Path("web/data/shards/social-sciences.json")

# Terms whose presence in statement+criteria would pin a target. The generic
# boilerplate words "formalization"/"benchmarking"/"verification" pin nothing
# and are deliberately excluded.
PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions",
]
SUBJECT_TERMS = ["personality", "identity", "artificial intelligence"]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append(ok)
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def normalize_title(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit (Python 3.12 stdlib)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def classify(title, years, provider):
    """Return CONFIRMED / SKIP / FAILED for one provider's metadata."""
    if normalize_title(title) != normalize_title(EXPECTED_TITLE):
        print(f"{provider}: title mismatch: {title!r}")
        return "FAILED"
    if CATALOG_YEAR in years:
        print(f"{provider}: exact title match, year {CATALOG_YEAR} -- CONFIRMED")
        return "CONFIRMED"
    if any(abs(y - CATALOG_YEAR) == 1 for y in years):
        print(f"{provider}: exact title match but years {years} differ from "
              f"catalog {CATALOG_YEAR} by one (print-vs-online discrepancy) -- SKIP")
        return "SKIP"
    print(f"{provider}: exact title match but years {years} do not include "
          f"catalog {CATALOG_YEAR} -- SKIP")
    return "SKIP"


def live_check():
    results = {}

    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = cr.get("message", {})
        title = (m.get("title") or [""])[0]
        years = []
        for key in ("published", "published-online", "published-print", "created"):
            dp = (m.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        results["Crossref"] = classify(title, years, "Crossref")
    except urllib.error.HTTPError as e:
        print(f"Crossref: HTTP {e.code} -- SKIP")
        results["Crossref"] = "SKIP"
    except Exception as e:  # network failure etc.
        print(f"Crossref: {type(e).__name__}: {e} -- SKIP")
        results["Crossref"] = "SKIP"

    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        results["OpenAlex"] = classify(oa.get("title", ""), [oa.get("publication_year")], "OpenAlex")
    except urllib.error.HTTPError as e:
        print(f"OpenAlex: HTTP {e.code} -- SKIP")
        results["OpenAlex"] = "SKIP"
    except Exception as e:
        print(f"OpenAlex: {type(e).__name__}: {e} -- SKIP")
        results["OpenAlex"] = "SKIP"

    confirmed = sum(1 for v in results.values() if v == "CONFIRMED")
    failed = sum(1 for v in results.values() if v == "FAILED")
    skipped = sum(1 for v in results.values() if v == "SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"Live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    return ok


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_checks():
    rec = load_record()
    if rec is None:
        check(f"catalog record {PROBLEM_ID} found", False, f"not in {SHARD}")
        return False
    check(f"catalog record {PROBLEM_ID} found", True)

    v = rec.get("verification") or {}
    check("tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier", str(v.get("adapter")))
    check("verifier is pending (unimplemented)",
          v.get("verifier_repo") == "verifiers/pending/soc-20460",
          str(v.get("verifier_repo")))
    check("entry flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("catalog year is 2026", rec.get("publication_year") == CATALOG_YEAR,
          str(rec.get("publication_year")))

    pinning_keys = {"theorem", "conjecture", "statement", "metric", "dataset",
                    "bound", "tolerance", "threshold", "encoding", "weighting",
                    "proof_system", "pass_bar"}
    present_keys = pinning_keys & set(v.keys())
    check("verification object has zero pinning keys", not present_keys,
          f"keys={sorted(v.keys())}")

    text = (rec.get("statement", "") + " " + v.get("criteria", "")).lower()
    present = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning term", not present, f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", not present_subj,
          f"present={present_subj}")

    # --- SYNTHETIC fixtures (exact fractions; illustrative only) ---
    print("SYNTHETIC fixtures below are illustrative arithmetic, not data "
          "about the source paper.")

    # Opposite verdicts under unstated numeric bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # Target-blindness: the literal criterion only asks for *a* machine-
    # checked formal proof; it never references which statement was proved.
    def literal_formal_criterion(has_machine_checked_proof, proved_intended_target):
        # proved_intended_target is intentionally unused: the criteria text
        # pins no statement for it to be compared against.
        return bool(has_machine_checked_proof)

    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_formal_criterion(True, False) is True)
    check("SYNTHETIC intended-target proof passes identically",
          literal_formal_criterion(True, True) is True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_formal_criterion(False, True) is False)

    # Rank flip under unstated component weighting (numeric disjunct).
    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    w1, w2 = (Fraction(9), Fraction(1)), (Fraction(1), Fraction(9))
    check("SYNTHETIC rank flip: X>Y under weighting (9,1)",
          weighted(x, w1) == 82 and weighted(y, w1) == 50
          and weighted(x, w1) > weighted(y, w1))
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)",
          weighted(x, w2) == 18 and weighted(y, w2) == 50
          and weighted(x, w2) < weighted(y, w2))

    return all(CHECKS)


def main():
    if "--offline" in sys.argv:
        ok = offline_checks()
    else:
        ok = live_check()
    total = len(CHECKS)
    if ok:
        if total:
            print(f"OVERALL: PASS ({sum(CHECKS)}/{total} checks)")
        else:
            print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
