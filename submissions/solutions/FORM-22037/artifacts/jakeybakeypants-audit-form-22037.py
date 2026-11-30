#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22037.

FORM-22037: "Normal Scalar Curvature Conjecture and its applications"
(2011, DOI 10.1016/j.jfa.2011.05.002), graded tier1_formal /
exact_numeric_verifier with a pending verifier.

Live mode (default): verify the source identity (title + year) via the
Crossref and OpenAlex APIs. At least one provider must confirm; HTTP
429/404 (or other fetch failures) count as SKIP for that provider.

Offline mode (--offline): no network. Checks the catalog record itself
and runs labeled SYNTHETIC exact-fraction fixtures showing that the
written acceptance criteria admit opposite verdicts under unstated bars
and are target-blind. These fixtures are synthetic; they make no claim
about the Normal Scalar Curvature Conjecture or any mathematics.

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.jfa.2011.05.002"
EXPECTED_YEAR = 2011
TITLE_KEYWORDS = ("scalar", "curvature")
PROBLEM_ID = "FORM-22037"

PINNING_TERMS = (
    "scalar", "curvature", "conjecture", "theorem", "lemma", "manifold",
    "metric", "bound", "tolerance", "dataset", "definition", "hypothesis",
    "assumption", "inequality", "encoding", "weighting", "threshold",
)
PINNING_KEYS = (
    "target", "statement_hash", "bound", "tolerance", "dataset",
    "metric", "threshold", "encoding", "proof_system", "weighting",
)


def repo_root() -> Path:
    # file -> artifacts/ -> FORM-22037/ -> solutions/ -> submissions/ -> repo root
    return Path(__file__).resolve().parents[4]


def load_record() -> dict:
    shard = repo_root() / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    raise SystemExit(f"FAIL: {PROBLEM_ID} not found in catalog shard")


def catalog_checks(record: dict) -> list:
    results = []
    ver = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = ver.get("criteria") or ""

    results.append(("tier is tier1_formal", ver.get("tier") == "tier1_formal"))
    results.append(("adapter is exact_numeric_verifier",
                    ver.get("adapter") == "exact_numeric_verifier"))
    results.append(("verifier still pending",
                    str(ver.get("verifier_repo", "")).startswith("verifiers/pending/")))
    results.append(("statement is boilerplate frontier text",
                    "Peer-reviewed open frontier" in statement))
    results.append(("criteria demand formal proof / exact verification",
                    "Formal proof" in criteria and "zero approximation" in criteria))
    results.append(("verification object has zero pinning keys",
                    not any(k in ver for k in PINNING_KEYS)))
    text = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in text]
    results.append((f"statement+criteria name no pinning terms (found: {found})",
                    not found))
    results.append(("publication year is 2011",
                    record.get("publication_year") == EXPECTED_YEAR))
    src_url = ((record.get("sources") or [{}])[0]).get("url", "")
    results.append(("source URL carries the DOI", DOI in src_url))
    return results


def synthetic_fixtures() -> list:
    """Labeled SYNTHETIC fixtures with exact fractions. No math claims."""
    results = []

    # Fixture 1 (SYNTHETIC): one score, two unstated bars -> opposite verdicts.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    results.append(("SYNTHETIC score 3/5 passes bar 1/2", score >= lenient))
    results.append(("SYNTHETIC score 3/5 fails bar 7/10", score < strict))
    results.append(("SYNTHETIC opposite verdicts on same score",
                    (score >= lenient) and (score < strict)))
    # Controls.
    results.append(("SYNTHETIC control 4/5 passes both bars",
                    Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict))
    results.append(("SYNTHETIC control 0 fails both bars",
                    Fraction(0) < lenient and Fraction(0) < strict))

    # Fixture 2 (SYNTHETIC): target-blind literal criterion.
    # The written criterion only asks that *a* formal proof be submitted;
    # it never names the target, so an unrelated-lemma proof passes it.
    def literal_criterion(proof_target):
        return proof_target is not None  # "a formal proof was submitted"

    results.append(("SYNTHETIC intended-target proof passes literal criterion",
                    literal_criterion("intended_target") is True))
    results.append(("SYNTHETIC unrelated-lemma proof passes literal criterion",
                    literal_criterion("unrelated_lemma") is True))
    results.append(("SYNTHETIC no-proof control fails literal criterion",
                    literal_criterion(None) is False))

    # Fixture 3 (SYNTHETIC): rank flip under two unstated weightings.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    w_a = (Fraction(9), Fraction(1))
    w_b = (Fraction(1), Fraction(9))
    results.append(("SYNTHETIC weighting A: X=82 > Y=50",
                    weighted(x, w_a) == 82 and weighted(y, w_a) == 50
                    and weighted(x, w_a) > weighted(y, w_a)))
    results.append(("SYNTHETIC weighting B: X=18 < Y=50 (rank flip)",
                    weighted(x, w_b) == 18 and weighted(y, w_b) == 50
                    and weighted(x, w_b) < weighted(y, w_b)))
    return results


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-spec-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref() -> str:
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    except urllib.error.HTTPError as e:
        return "SKIP" if e.code in (404, 429) else "FAIL"
    except Exception:
        return "SKIP"
    msg = data.get("message") or {}
    titles = msg.get("title") or []
    title = titles[0].lower() if titles else ""
    year = None
    for key in ("published-print", "published-online", "issued"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
        if parts:
            year = parts[0]
            break
    ok = all(k in title for k in TITLE_KEYWORDS) and year == EXPECTED_YEAR
    return "PASS" if ok else "FAIL"


def check_openalex() -> str:
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    except urllib.error.HTTPError as e:
        return "SKIP" if e.code in (404, 429) else "FAIL"
    except Exception:
        return "SKIP"
    title = (data.get("title") or data.get("display_name") or "").lower()
    year = data.get("publication_year")
    ok = all(k in title for k in TITLE_KEYWORDS) and year == EXPECTED_YEAR
    return "PASS" if ok else "FAIL"


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    ok = True

    record = load_record()
    for name, passed in catalog_checks(record):
        print(f"{'PASS' if passed else 'FAIL'} catalog: {name}")
        ok = ok and passed

    for name, passed in synthetic_fixtures():
        print(f"{'PASS' if passed else 'FAIL'} fixture: {name}")
        ok = ok and passed

    if offline:
        print("SKIP live: offline mode")
    else:
        cr = check_crossref()
        oa = check_openalex()
        print(f"{cr} live: Crossref title+year for DOI {DOI}")
        print(f"{oa} live: OpenAlex title+year for DOI {DOI}")
        live_ok = (cr == "PASS" or oa == "PASS") and cr != "FAIL" and oa != "FAIL"
        ok = ok and live_ok

    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
