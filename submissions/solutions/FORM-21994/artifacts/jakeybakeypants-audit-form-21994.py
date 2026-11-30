#!/usr/bin/env python3
"""Spec audit artifact for FORM-21994.

FORM-21994 is "Singular support of coherent sheaves and the geometric
Langlands conjecture" (2014, DOI 10.1007/s00029-014-0167-5). The catalog
grades it tier1_formal / exact_numeric_verifier, demanding a formal proof
(Lean 4 / Coq) or exact verification with zero approximation. The catalog
entry itself names no theorem, definition, conjecture statement, or proof
target, and its verifier is still pending.

Live mode (default): confirms the source identity against Crossref and
OpenAlex (title + year). A provider that is rate-limited (HTTP 429) or
unreachable is SKIPped; at least one provider must confirm.

Offline mode (--offline): exact checks on the catalog entry plus labeled
SYNTHETIC fixtures showing that, with no pinned target, the literal
criterion is target-blind (an unrelated formal proof passes exactly like
an intended-target proof) and that pass/fail verdicts flip on unstated
bars and unstated metric weightings.

No mathematics claim is made. All numeric fixtures are synthetic and
labeled as such.
"""

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s00029-014-0167-5"
EXPECTED_TITLE = "Singular support of coherent sheaves and the geometric Langlands conjecture"
EXPECTED_YEAR = 2014
UA = "unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"

PASS = "PASS"
FAIL = "FAIL"
SKIP = "SKIP"

results = []


def record(name, status, detail=""):
    results.append((name, status, detail))
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                year = dp[0][0]
                break
        ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        record("Crossref identity (title+year)", PASS if ok else FAIL,
               f"title={title!r} year={year}")
        confirmed += 1 if ok else 0
    except Exception as e:
        record("Crossref identity (title+year)", SKIP, f"unreachable/rate-limited: {e}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        ok = norm(title) == norm(EXPECTED_TITLE) and year == EXPECTED_YEAR
        record("OpenAlex identity (title+year)", PASS if ok else FAIL,
               f"title={title!r} year={year}")
        confirmed += 1 if ok else 0
    except Exception as e:
        record("OpenAlex identity (title+year)", SKIP, f"unreachable/rate-limited: {e}")
    record("At least one provider confirms identity", PASS if confirmed >= 1 else FAIL,
           f"confirmed by {confirmed} provider(s)")


def offline_checks():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == "FORM-21994"), None)
    record("Catalog entry FORM-21994 exists", PASS if entry else FAIL)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    record("Status is open", PASS if entry.get("status") == "open" else FAIL, str(entry.get("status")))
    record("Tier is tier1_formal", PASS if ver.get("tier") == "tier1_formal" else FAIL, str(ver.get("tier")))
    record("Adapter is exact_numeric_verifier",
           PASS if ver.get("adapter") == "exact_numeric_verifier" else FAIL, str(ver.get("adapter")))
    record("Verifier is pending",
           PASS if ver.get("verifier_repo") == "verifiers/pending/form-21994" else FAIL,
           str(ver.get("verifier_repo")))
    criteria = ver.get("criteria", "")
    record("Criteria demand formal proof / zero approximation",
           PASS if ("Formal proof" in criteria and "zero approximation" in criteria) else FAIL)
    statement = entry.get("statement", "")
    record("Statement is boilerplate ('Peer-reviewed open frontier')",
           PASS if statement.startswith("Peer-reviewed open frontier") else FAIL)

    pinning_keys = {"theorem", "lemma", "conjecture", "definition", "target", "dataset",
                    "metric", "threshold", "bound", "proof_target", "statement_formal",
                    "lean_statement", "coq_statement"}
    present_keys = pinning_keys & set(ver.keys())
    record("Verification object has zero pinning keys",
           PASS if not present_keys else FAIL, f"keys={sorted(ver.keys())}")

    haystack = f"{statement} {criteria}"
    pinning_terms = ["theorem", "lemma", "definition", "dataset", "metric", "threshold",
                     "hypothesis", "coherent sheaf", "sheaves", "singular support",
                     "langlands", "conjecture", "category", "stack", "perverse",
                     "microlocal", "spectral", "affine", "curve", "group", "bound"]
    found = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", haystack, re.I)]
    record("Statement+criteria name zero pinning terms",
           PASS if not found else FAIL, f"found={found}")

    # --- Labeled SYNTHETIC fixtures (exact fractions; no mathematics claim) ---
    # Fixture 1: same score, opposite verdicts under two unstated bars.
    score, weak_bar, strong_bar, control = Fraction(3, 5), Fraction(1, 2), Fraction(7, 10), Fraction(4, 5)
    record("SYNTHETIC: score 3/5 passes weak bar 1/2", PASS if score >= weak_bar else FAIL)
    record("SYNTHETIC: score 3/5 fails strong bar 7/10 (opposite verdict)",
           PASS if score < strong_bar else FAIL)
    record("SYNTHETIC: control 4/5 passes both bars",
           PASS if control >= weak_bar and control >= strong_bar else FAIL)

    # Fixture 2: literal criterion ("a formal proof exists") is target-blind.
    def literal_criterion(has_formal_proof):
        return has_formal_proof  # criterion names no target, so any proof qualifies

    intended = literal_criterion(True)    # proof of the intended conjecture statement
    unrelated = literal_criterion(True)   # proof of an unrelated lemma
    none = literal_criterion(False)       # no proof at all
    record("SYNTHETIC: unrelated-lemma proof passes literal criterion like intended proof (target-blind)",
           PASS if intended and unrelated else FAIL)
    record("SYNTHETIC: no-proof control fails literal criterion", PASS if not none else FAIL)

    # Fixture 3: rank flip across two unstated metric weightings.
    def weighted(x, y, w1, w2):
        return w1 * x + w2 * y

    x, y = (9, 1), (5, 5)
    a1, b1 = weighted(*x, 9, 1), weighted(*y, 9, 1)   # 82 vs 50
    a2, b2 = weighted(*x, 1, 9), weighted(*y, 1, 9)   # 18 vs 50
    record("SYNTHETIC: X(9,1)/Y(5,5) rank flip 82>50 vs 18<50 across weightings",
           PASS if (a1 > b1 and a2 < b2) else FAIL, f"{a1}>{b1} and {a2}<{b2}")


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
    failed = [r for r in results if r[1] == FAIL]
    print(f"OVERALL: {'FAIL' if failed else 'PASS'} ({len(results) - len(failed)}/{len(results)} checks not failed)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
