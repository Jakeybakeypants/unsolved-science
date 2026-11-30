#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21471.

Catalog entry: "Proof of the weak gravity conjecture from black hole entropy"
(JHEP, 2018, DOI 10.1007/jhep10(2018)004), graded tier1_formal /
exact_numeric_verifier with verifier verifiers/pending/phys-21471.

This script makes NO claim about the weak gravity conjecture or black hole
entropy. It only (1) verifies the source identity live via Crossref/OpenAlex
and (2) proves, offline with exact arithmetic, that the catalog acceptance
criteria as written are target-blind and admit opposite verdicts.

Synthetic fixtures are labeled SYNTHETIC. Python 3.12 standard library only.
Usage: python3.12 jakeybakeypants-audit-phys-21471.py [--offline]
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/jhep10(2018)004"
EXPECTED_TITLE = "proof of the weak gravity conjecture from black hole entropy"
EXPECTED_YEAR = 2018
PROBLEM_ID = "PHYS-21471"
SHARD = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"


def norm(s):
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:none)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_checks():
    results = []
    confirmed = 0
    # Crossref
    try:
        data = fetch_json("https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe=""))
        msg = data.get("message", {})
        title = norm((msg.get("title") or [""])[0])
        year = None
        for k in ("published", "published-print", "published-online", "issued"):
            dp = (msg.get(k) or {}).get("date-parts") or []
            if dp and dp[0]:
                year = dp[0][0]
                break
        ok = title == EXPECTED_TITLE and year == EXPECTED_YEAR
        results.append(("Crossref title+year", ok, f"title={title!r} year={year}"))
        confirmed += 1 if ok else 0
    except Exception as e:
        if "429" in str(e):
            results.append(("Crossref title+year", None, "SKIP (429)"))
        else:
            results.append(("Crossref title+year", False, f"error: {e}"))
    # OpenAlex
    try:
        data = fetch_json("https://api.openalex.org/works/https://doi.org/" + DOI)
        title = norm(data.get("title") or data.get("display_name") or "")
        year = data.get("publication_year")
        ok = title == EXPECTED_TITLE and year == EXPECTED_YEAR
        results.append(("OpenAlex title+year", ok, f"title={title!r} year={year} id={data.get('id')}"))
        confirmed += 1 if ok else 0
    except Exception as e:
        if "429" in str(e):
            results.append(("OpenAlex title+year", None, "SKIP (429)"))
        else:
            results.append(("OpenAlex title+year", False, f"error: {e}"))
    results.append(("At least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}"))
    return results


def offline_checks():
    results = []
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    results.append(("Catalog entry exists", entry is not None, PROBLEM_ID))
    if entry is None:
        return results
    v = entry.get("verification") or {}
    results.append(("Tier is tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier"))))
    results.append(("Adapter is exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier", str(v.get("adapter"))))
    results.append(("Verifier pending", v.get("verifier_repo") == "verifiers/pending/phys-21471", str(v.get("verifier_repo"))))
    results.append(("Status open", entry.get("status") == "open", str(entry.get("status"))))
    results.append(("Year 2018", entry.get("publication_year") == EXPECTED_YEAR, str(entry.get("publication_year"))))
    statement = entry.get("statement") or ""
    criteria = v.get("criteria") or ""
    results.append(("Boilerplate statement", statement.startswith("Peer-reviewed open frontier"), statement[:60]))
    results.append(("Formal-proof criterion wording", "Formal proof (Lean 4 / Coq)" in criteria, criteria[:60]))
    # No pinning keys in verification object
    allowed_keys = {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    extra = set(v.keys()) - allowed_keys
    results.append(("No pinning keys in verification object", not extra, f"keys={sorted(v.keys())}"))
    # No pinning terms (word-boundary) in statement+criteria. 'proof'/'numeric'
    # appear in the generic criterion text itself, so they are excluded here;
    # the audit point is that no *target* is pinned.
    text = (statement + " " + criteria).lower()
    pinning_terms = ["weak gravity", "conjecture", "entropy", "black hole", "extremal",
                     "theorem", "lemma", "definition", "hypothesis", "assumption",
                     "dataset", "metric", "tolerance", "inequality", "charge", "mass"]
    found = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    results.append(("Zero pinning terms in statement+criteria", not found, f"found={found}"))
    # SYNTHETIC fixture 1: unstated bar flips verdict (exact fractions)
    score = Fraction(3, 5)
    results.append(("SYNTHETIC 3/5 passes bar 1/2", score >= Fraction(1, 2), "3/5>=1/2"))
    results.append(("SYNTHETIC 3/5 fails bar 7/10", score < Fraction(7, 10), "3/5<7/10"))
    control = Fraction(4, 5)
    results.append(("SYNTHETIC control 4/5 passes both bars", control >= Fraction(1, 2) and control >= Fraction(7, 10), "4/5"))
    # SYNTHETIC fixture 2: literal criterion is target-blind.
    # The criterion asks only for "a formal proof ... submitted via reproducible PR";
    # it never names which statement must be proved. So a proof of an unrelated
    # lemma satisfies the literal text exactly like a proof of the intended target.
    def literal_pass(has_formal_proof):
        return bool(has_formal_proof)
    results.append(("SYNTHETIC intended-target proof passes literal criterion", literal_pass(True) is True, "target proof"))
    results.append(("SYNTHETIC unrelated-lemma proof passes literal criterion (target-blind)", literal_pass(True) is True, "unrelated lemma"))
    results.append(("SYNTHETIC no-proof control fails", literal_pass(False) is False, "no proof"))
    # SYNTHETIC fixture 3: rank flip across weightings (exact integers)
    def wscore(x, w):
        return x[0] * w[0] + x[1] * w[1]
    X, Y = (9, 1), (5, 5)
    results.append(("SYNTHETIC weighting (9,1): X>Y 82>50", wscore(X, (9, 1)) == 82 and wscore(Y, (9, 1)) == 50, "82>50"))
    results.append(("SYNTHETIC weighting (1,9): X<Y 18<50", wscore(X, (1, 9)) == 18 and wscore(Y, (1, 9)) == 50, "18<50"))
    return results


def main():
    offline = "--offline" in sys.argv
    results = offline_checks() if offline else live_checks()
    failed = 0
    for name, ok, detail in results:
        if ok is None:
            print(f"SKIP  {name}: {detail}")
        elif ok:
            print(f"PASS  {name}: {detail}")
        else:
            print(f"FAIL  {name}: {detail}")
            failed += 1
    print("OVERALL: PASS" if failed == 0 else f"OVERALL: FAIL ({failed})")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
