#!/usr/bin/env python3.12
"""Spec audit artifact for HUM-20113.

"Tuberculosis and cretinism in the Lombrosian school, an open question"
(Caterina Pangrazzi, 2022; OpenAlex W7220350637, no DOI).

The catalog grades this history-of-medicine paper tier3_hybrid_lab /
protocol_peer_review, requiring "experimental lab confirmation or expert
review", but names no hypothesis, metric, dataset, assay, or protocol, and
the verifier is still pending. This artifact:

  * live mode (default): verifies the source identity against OpenAlex
    (title + year), and reports that the record carries no DOI;
  * --offline mode: reads the local catalog entry, asserts the grading
    facts, and demonstrates with labeled SYNTHETIC exact fixtures that
    the same submission receives opposite verdicts under equally
    plausible unstated pass bars, and that the "lab confirmation or
    expert review" disjunction is itself ambiguous.

No claim about tuberculosis, cretinism, or the Lombrosian school is made;
all numeric fixtures are synthetic and labeled as such.

Stdlib only. Exit 0 iff OVERALL: PASS.
"""

import argparse
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "HUM-20113"
OPENALEX_ID = "W7220350637"
EXPECTED_TITLE = "Tuberculosis and cretinism in the Lombrosian school, an open question"
EXPECTED_YEAR = 2022

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def live_check():
    url = f"https://api.openalex.org/works/{OPENALEX_ID}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    title = data.get("title") or ""
    year = data.get("publication_year")
    doi = data.get("doi")
    check("OpenAlex title matches catalog title", title == EXPECTED_TITLE, title)
    check("OpenAlex publication year is 2022", year == EXPECTED_YEAR, str(year))
    check("OpenAlex record carries no DOI (expected)", doi is None, str(doi))


def offline_check():
    shard = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "arts-humanities.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("title matches", entry.get("title") == EXPECTED_TITLE, entry.get("title", ""))
    check("status open", entry.get("status") == "open")
    check("year 2022", entry.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/hum-20113", str(ver.get("verifier_repo")))
    check("criteria demand lab confirmation or expert review",
          "lab confirmation" in criteria and "expert review" in criteria, criteria)
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement, statement[:60])
    pinning_terms = ["hypothesis", "metric", "dataset", "assay", "protocol:", "threshold",
                     "cohort", "sample size", "p-value", "effect size"]
    blob = (statement + " " + criteria).lower()
    present = [t for t in pinning_terms if t in blob]
    check("no pinning terms in statement+criteria", present == [], f"present={present}")
    pinning_keys = {"hypothesis", "metric", "dataset", "assay", "protocol", "threshold", "cohort"}
    keys = set(ver.keys())
    check("no pinning keys in verification object", keys.isdisjoint(pinning_keys), f"keys={sorted(keys)}")

    # ---- Labeled SYNTHETIC fixtures (exact fractions; no real data) ----
    print("-- SYNTHETIC fixtures (exact; illustrate unstated-bar ambiguity only) --")
    screen, lab = Fraction(7, 10), Fraction(3, 5)

    def two_stage(screen_score, lab_score, screen_bar, lab_bar):
        return screen_score >= screen_bar and lab_score >= lab_bar

    lenient = two_stage(screen, lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(screen, lab, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC 7/10 + 3/5 passes lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC same scores fail strict bars (4/5, 3/4) -> opposite verdict", strict is False)
    zero = two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
    check("SYNTHETIC zero control fails both readings", zero is False)
    strong = two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC 9/10 + 9/10 passes even strict bars (control)", strong is True)

    # The "lab confirmation OR expert review" disjunction is ambiguous:
    # an expert-only submission passes the OR-reading, fails a lab-required reading.
    def or_reading(has_lab, has_expert):
        return has_lab or has_expert

    def lab_required_reading(has_lab, has_expert):
        return has_lab

    check("SYNTHETIC expert-only submission passes OR-reading", or_reading(False, True) is True)
    check("SYNTHETIC expert-only submission fails lab-required reading -> opposite verdict",
          lab_required_reading(False, True) is False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="run catalog + synthetic-fixture checks only")
    args = ap.parse_args()
    if args.offline:
        offline_check()
    else:
        live_check()
    ok = all(RESULTS) and RESULTS
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
