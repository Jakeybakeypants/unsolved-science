#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21742 (Unsolved Science).

FORM-21742 catalogs "Foundations & Trends in Multimodal Machine Learning:
Principles, Challenges, and Open Questions" (Liang, Zadeh & Morency, ACM
Computing Surveys, 2024; DOI 10.1145/3656580) as tier1_formal /
exact_numeric_verifier, demanding a formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation. The catalog
statement and criteria name no theorem, definition, dataset, metric, or
numeric target, and the verifier is still verifiers/pending/form-21742.

This artifact proves, with exact arithmetic, that the acceptance criteria
as written admit opposite verdicts for the same submission:

1. Live source check (default mode): verifies the DOI's bibliographic
   identity against Crossref and OpenAlex and confirms the catalog entry
   (title / year / tier / adapter / pending verifier).
2. Offline exact test (--offline): checks the catalog text for the
   absence of any pinned target, then runs labeled SYNTHETIC fixtures
   showing (a) the same score passes one compliant reading of the
   criterion and fails another, (b) the criterion is target-blind (a
   proof of an unrelated lemma satisfies the literal text exactly like a
   proof of any intended target), and (c) with no named metric, two
   candidate results swap ranks under different compliant weightings.

The synthetic fixtures prove nothing about multimodal machine learning;
they prove only that the catalog criteria, as written, do not determine
a unique verdict.

Usage:
    python3.12 jakeybakeypants-audit-form-21742.py            # live check
    python3.12 jakeybakeypants-audit-form-21742.py --offline  # exact test

Exit code 0 iff OVERALL: PASS.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1145/3656580"
EXPECTED_TITLE = (
    "Foundations & Trends in Multimodal Machine Learning: "
    "Principles, Challenges, and Open Questions"
)
EXPECTED_YEAR = 2024
PROBLEM_ID = "FORM-21742"

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def load_catalog_entry():
    here = Path(__file__).resolve()
    # artifacts/ -> FORM-21742/ -> solutions/ -> submissions/ -> repo root
    shard = here.parents[4] / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"catalog entry {PROBLEM_ID} not found in {shard}")


def catalog_checks(entry):
    v = entry.get("verification") or {}
    check("catalog title matches source title", entry.get("title") == EXPECTED_TITLE,
          repr(entry.get("title")))
    check("catalog status is open", entry.get("status") == "open")
    check("catalog publication_year is 2024", entry.get("publication_year") == EXPECTED_YEAR)
    check("catalog tier is tier1_formal", v.get("tier") == "tier1_formal")
    check("catalog adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier")
    check("catalog verifier is still pending",
          v.get("verifier_repo") == "verifiers/pending/form-21742",
          repr(v.get("verifier_repo")))
    check("criteria demand a formal proof",
          "Formal proof" in (v.get("criteria") or ""))
    text = (entry.get("statement") or "") + " " + (v.get("criteria") or "")
    pinning_terms = [
        "theorem", "lemma", "definition", "dataset", "metric", "accuracy",
        "baseline", "hypothesis", "sample", "threshold", "multimodal",
        "fusion", "alignment", "modality", "representation", "numeric target",
    ]
    present = [t for t in pinning_terms if t.lower() in text.lower()]
    check("statement+criteria name no theorem/dataset/metric/target",
          present == [], f"present={present}")
    check("statement is boilerplate (no problem-specific content)",
          "Peer-reviewed open frontier" in (entry.get("statement") or ""))


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live_checks(entry):
    confirmed = 0
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        title = (cr.get("title") or [""])[0].replace("&amp;", "&")
        year = ((cr.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        check("Crossref title matches catalog", title == EXPECTED_TITLE, repr(title))
        check("Crossref year is 2024", year == EXPECTED_YEAR, repr(year))
        check("Crossref type is journal-article (a survey venue)",
              cr.get("type") == "journal-article", repr(cr.get("type")))
        confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] Crossref returned HTTP {e.code}; relying on other provider")
    except Exception as e:  # network failure is not evidence either way
        print(f"[SKIP] Crossref unreachable: {e}")
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        check("OpenAlex title matches catalog", oa.get("title") == EXPECTED_TITLE,
              repr(oa.get("title")))
        check("OpenAlex year is 2024", oa.get("publication_year") == EXPECTED_YEAR,
              repr(oa.get("publication_year")))
        confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] OpenAlex returned HTTP {e.code}; relying on other provider")
    except Exception as e:
        print(f"[SKIP] OpenAlex unreachable: {e}")
    check("at least one live provider confirmed the source identity", confirmed >= 1,
          f"confirmed={confirmed}")


def offline_checks(entry):
    catalog_checks(entry)

    # SYNTHETIC fixture 1: unstated bar -> opposite verdicts for one score.
    score = Fraction(3, 5)
    weak_bar = Fraction(1, 2)
    strong_bar = Fraction(7, 10)
    passes_weak = score > weak_bar
    passes_strong = score > strong_bar
    check("SYNTHETIC: same score 3/5 passes weak bar 1/2, fails strong bar 7/10",
          passes_weak and not passes_strong)

    # SYNTHETIC fixture 2: target-blindness. The literal criterion asks only
    # for "a formal proof ... submitted via reproducible PR" and names no
    # theorem, so any compiled proof satisfies the text identically.
    def literal_criterion(proof_of_named_target: bool, any_proof_submitted: bool) -> bool:
        # No target is named in the catalog, so the checkable text reduces to
        # "a formal proof was submitted".
        return any_proof_submitted

    intended = literal_criterion(proof_of_named_target=True, any_proof_submitted=True)
    unrelated = literal_criterion(proof_of_named_target=False, any_proof_submitted=True)
    none = literal_criterion(proof_of_named_target=False, any_proof_submitted=False)
    check("SYNTHETIC: unrelated-lemma proof passes literal criterion like intended proof",
          intended and unrelated and not none)

    # SYNTHETIC fixture 3: no named metric -> rank flip under two compliant
    # weightings of two exact sub-scores.
    x = (9, 1)
    y = (5, 5)
    w1 = (9, 1)
    w2 = (1, 9)
    x1 = w1[0] * x[0] + w1[1] * x[1]
    y1 = w1[0] * y[0] + w1[1] * y[1]
    x2 = w2[0] * x[0] + w2[1] * x[1]
    y2 = w2[0] * y[0] + w2[1] * y[1]
    check("SYNTHETIC: X(9,1)/Y(5,5) rank flips between weightings (82>50 vs 18<50)",
          x1 > y1 and x2 < y2, f"W1 X={x1} Y={y1}; W2 X={x2} Y={y2}")


def main():
    offline = "--offline" in sys.argv[1:]
    entry = load_catalog_entry()
    if offline:
        offline_checks(entry)
    else:
        catalog_checks(entry)
        live_checks(entry)
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks: {FAILURES})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
