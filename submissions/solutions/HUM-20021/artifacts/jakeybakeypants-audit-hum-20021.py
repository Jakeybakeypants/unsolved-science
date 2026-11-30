#!/usr/bin/env python3
"""Spec-audit artifact for HUM-20021.

Problem: "The Core Concepts, Competencies, and Grand Challenges of
Comparative Vertebrate Anatomy and Morphology" (DOI 10.1093/iob/obac019,
2022) is catalogued as tier3_hybrid_lab / protocol_peer_review requiring
in-silico screening followed by experimental lab confirmation or expert
review, but the catalog entry names no hypothesis, taxon, character,
metric, dataset, protocol, threshold, or review rubric, and the verifier
is pending (verifiers/pending/hum-20021).

Live mode (default): verifies source identity against Crossref and
OpenAlex (title match, year 2022, titles agree).
Offline mode (--offline): exact catalog-text checks plus labeled
SYNTHETIC fixtures proving the criterion as written admits opposite
verdicts for the same submission. The fixtures prove criterion
ambiguity only; they make no claim about anatomy or morphology.

Python 3.12 standard library only. Deterministic.
"""

import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1093/iob/obac019"
EXPECTED_TITLE = (
    "The Core Concepts, Competencies, and Grand Challenges of "
    "Comparative Vertebrate Anatomy and Morphology"
)
EXPECTED_YEAR = 2022
PROBLEM_ID = "HUM-20021"

REPO_ROOT = Path(__file__).resolve().parents[4]
SHARD = REPO_ROOT / "web" / "data" / "shards" / "arts-humanities.json"


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    ok = True
    cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
    cr_title = (cr.get("title") or [""])[0]
    cr_year = ((cr.get("published") or cr.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    cr_ok = cr_title == EXPECTED_TITLE and cr_year == EXPECTED_YEAR
    print(f"Crossref title: {cr_title!r}, year {cr_year} — {'PASS' if cr_ok else 'FAIL'}")
    ok = ok and cr_ok

    oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    oa_title = oa.get("title") or ""
    oa_year = oa.get("publication_year")
    oa_ok = oa_title == EXPECTED_TITLE and oa_year == EXPECTED_YEAR
    print(f"OpenAlex title: {oa_title!r}, year {oa_year} — {'PASS' if oa_ok else 'FAIL'}")
    ok = ok and oa_ok

    agree = cr_title == oa_title
    print(f"Crossref/OpenAlex titles agree — {'PASS' if agree else 'FAIL'}")
    ok = ok and agree
    return ok


def load_entry():
    data = json.loads(SHARD.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {SHARD}")


def offline_check():
    ok = True
    entry = load_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    def check(label, cond):
        nonlocal ok
        print(f"{label} — {'PASS' if cond else 'FAIL'}")
        ok = ok and cond

    check("Catalog title matches source title", entry.get("title") == EXPECTED_TITLE)
    check("Catalog status is open", entry.get("status") == "open")
    check("Tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("Criteria require lab confirmation / expert review",
          "lab confirmation" in criteria.lower() and "expert review" in criteria.lower())
    check("Verifier is pending", ver.get("verifier_repo") == "verifiers/pending/hum-20021")

    # The entry must name a testable target for a lab benchmark to be decidable.
    # None of these pinning terms appear in statement+criteria.
    pinning_terms = ["hypothesis", "taxon", "character", "metric", "dataset",
                     "protocol", "threshold", "assay", "specimen", "population",
                     "rubric", "vertebrate", "anatomy", "morphology", "competenc"]
    present = [t for t in pinning_terms if t in text]
    check(f"No pinning terms in statement+criteria (found: {present or 'none'})", not present)

    # No structured keys pin a task either.
    pinning_keys = [k for k in ("hypothesis", "metric", "dataset", "protocol",
                                "threshold", "taxon", "character", "rubric")
                    if k in entry or k in ver]
    check(f"No pinning keys in entry/verification (found: {pinning_keys or 'none'})",
          not pinning_keys)

    # SYNTHETIC fixture 1 (labeled synthetic; proves ambiguity, not anatomy):
    # one synthetic study with exact confirmation score 3/5. The catalog names
    # no threshold, so a lenient unstated threshold (1/2) passes it while a
    # strict unstated threshold (7/10) fails it — opposite verdicts, same study.
    score = Fraction(3, 5)
    lenient = score >= Fraction(1, 2)
    strict = score >= Fraction(7, 10)
    check("SYNTHETIC fixture 1: same study passes lenient threshold, fails strict",
          lenient is True and strict is False)

    # SYNTHETIC fixture 2 (labeled synthetic): two synthetic protocols with
    # exact component scores rank-flip under different unstated weightings.
    # Protocol X: screening 9, lab 1. Protocol Y: screening 5, lab 5.
    # Weighting (9,1): X=82 > Y=50. Weighting (1,9): X=18 < Y=50.
    def weighted(s, l, ws, wl):
        return ws * s + wl * l
    x1, y1 = weighted(9, 1, 9, 1), weighted(5, 5, 9, 1)
    x2, y2 = weighted(9, 1, 1, 9), weighted(5, 5, 1, 9)
    check("SYNTHETIC fixture 2: protocol ranking flips with unstated weights",
          x1 > y1 and x2 < y2)

    # Control: a submission with no screening and no lab work fails under
    # every reading (the criterion is not vacuous — it is undecidable).
    control = Fraction(0, 1) >= Fraction(1, 2)
    check("Control: zero-score submission fails (criterion non-vacuous)", control is False)

    return ok


def main():
    if "--offline" in sys.argv:
        ok = offline_check()
    else:
        ok = live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
