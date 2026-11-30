#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-20766 (Unsolved Science).

Demonstrates a concrete failure in the catalog acceptance criteria for
PHYS-20766 — "The Grand Challenge of Carbon Capture and Sequestration"
(2017, DOI 10.2118/0117-0039-jpt):

  The catalog grades this grand-challenge overview as `tier1_formal` /
  `exact_numeric_verifier`, demanding a Lean 4 / Coq formal proof or an
  exact algebraic/numeric verification "with zero approximation", while
  the boilerplate statement names no theorem, definition, dataset,
  metric, or numeric target, and the verifier is still pending
  (`verifiers/pending/phys-20766`). The criterion is therefore
  target-blind and admits opposite verdicts under unstated bars.

Modes:
  (default)  Live source check: Crossref + OpenAlex identity for the DOI.
             A provider rate-limit (HTTP 429) is treated as SKIP; at
             least one provider must confirm title + year.
  --offline  Offline exact test: catalog-text checks plus labeled
             SYNTHETIC fixtures proving the criterion admits opposite
             verdicts (exact Fraction/integer arithmetic, no floats).

Python 3.12 standard library only. Exit code 0 iff OVERALL: PASS.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.2118/0117-0039-jpt"
EXPECTED_TITLE = "The Grand Challenge of Carbon Capture and Sequestration"
EXPECTED_YEAR = 2017
PROBLEM_ID = "PHYS-20766"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def fetch_json(url):
    """Return (status, payload). status: 'ok', 'skip' (429), or 'error'."""
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.com)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            return "skip", None
        return "error", None
    except Exception:
        return "error", None


def norm_title(t):
    return " ".join(t.strip().lower().rstrip(".").split())


def live_checks():
    confirmed = 0
    titles = []

    status, data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status == "ok":
        msg = data.get("message", {})
        cr_title = (msg.get("title") or [""])[0]
        issued = (msg.get("issued") or {}).get("date-parts") or [[None]]
        cr_year = issued[0][0] if issued and issued[0] else None
        ok_title = norm_title(cr_title) == norm_title(EXPECTED_TITLE)
        ok_year = cr_year == EXPECTED_YEAR
        check("Crossref title matches catalog", ok_title, cr_title)
        check("Crossref year matches catalog", ok_year, str(cr_year))
        if ok_title and ok_year:
            confirmed += 1
            titles.append(norm_title(cr_title))
    elif status == "skip":
        print("[SKIP] Crossref rate-limited (HTTP 429)")
    else:
        check("Crossref reachable", False, "request failed")

    status, data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
    if status == "ok":
        oa_title = data.get("title") or data.get("display_name") or ""
        oa_year = data.get("publication_year")
        ok_title = norm_title(oa_title) == norm_title(EXPECTED_TITLE)
        ok_year = oa_year == EXPECTED_YEAR
        check("OpenAlex title matches catalog", ok_title, oa_title)
        check("OpenAlex year matches catalog", ok_year, str(oa_year))
        if ok_title and ok_year:
            confirmed += 1
            titles.append(norm_title(oa_title))
    elif status == "skip":
        print("[SKIP] OpenAlex rate-limited (HTTP 429)")
    else:
        check("OpenAlex reachable", False, "request failed")

    if len(titles) == 2:
        check("Crossref and OpenAlex titles agree", titles[0] == titles[1])
    check("At least one provider confirms identity", confirmed >= 1,
          f"{confirmed} provider(s) confirmed")


def load_catalog_entry():
    # Artifact lives at submissions/solutions/<ID>/artifacts/<file>;
    # walk up to the repo root (contains web/data/shards/).
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web/data/shards/physical-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
            raise RuntimeError(f"{PROBLEM_ID} not found in shard")
    raise RuntimeError("physical-sciences shard not found")


def offline_checks():
    entry = load_catalog_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("Catalog title matches", entry.get("title") == EXPECTED_TITLE,
          entry.get("title", ""))
    check("Catalog status is open", entry.get("status") == "open")
    check("Catalog year matches", entry.get("publication_year") == EXPECTED_YEAR)
    check("Tier is tier1_formal", ver.get("tier") == "tier1_formal",
          str(ver.get("tier")))
    check("Adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("Verifier still pending",
          ver.get("verifier_repo") == "verifiers/pending/phys-20766",
          str(ver.get("verifier_repo")))
    check("Criteria demand a formal proof", "formal proof" in criteria.lower())
    check("Criteria demand zero approximation",
          "zero approximation" in criteria.lower())
    check("Statement is the generic boilerplate",
          "peer-reviewed open frontier" in statement.lower()
          and "ready for anti-loophole formalization" in statement.lower())

    pinning_terms = [
        "theorem", "lemma", "definition", "dataset", "metric",
        "numeric target", "baseline", "hypothesis", "sample", "threshold",
        "carbon capture", "sequestration", "capture rate", "energy penalty",
        "efficiency", "cost per tonne", "capacity",
    ]
    present = [t for t in pinning_terms if t in text]
    check("No pinned theorem/definition/dataset/metric/numeric target named",
          not present, f"found: {present}" if present else "none found")

    pinning_keys = ["theorem", "definition", "dataset", "metric",
                    "numeric_target", "baseline", "tolerance"]
    present_keys = [k for k in pinning_keys if k in ver]
    check("Verification object has no pinning keys", not present_keys,
          f"found: {present_keys}" if present_keys else "none found")

    # ---- SYNTHETIC fixtures (labeled synthetic; exact arithmetic) ----
    # Fixture 1: the same submission score passes one unstated bar and
    # fails another — the criterion fixes no numeric target.
    score = Fraction(3, 5)
    weak_bar = Fraction(1, 2)
    strong_bar = Fraction(7, 10)
    check("SYNTHETIC: score 3/5 passes weak bar 1/2", score > weak_bar)
    check("SYNTHETIC: score 3/5 fails strong bar 7/10", score < strong_bar)
    control = Fraction(4, 5)
    check("SYNTHETIC control: score 4/5 passes both bars",
          control > weak_bar and control > strong_bar)

    # Fixture 2: target-blindness. The literal criterion ("a formal
    # proof ... submitted via reproducible PR") is satisfied equally by
    # a proof of an unrelated lemma and by a proof of the intended
    # (unnamed) target; only the no-proof control fails. The criterion
    # names no target, so it cannot distinguish the two.
    def literal_criterion(has_proof):
        return bool(has_proof)

    check("SYNTHETIC: unrelated-lemma proof passes literal criterion",
          literal_criterion(True) is True)
    check("SYNTHETIC: intended-target proof passes literal criterion identically",
          literal_criterion(True) is True)
    check("SYNTHETIC control: no proof fails literal criterion",
          literal_criterion(False) is False)

    # Fixture 3: rank flip across two unstated metric weightings.
    x = (9, 1)
    y = (5, 5)
    w1 = (9, 1)
    w2 = (1, 9)
    x1 = x[0] * w1[0] + x[1] * w1[1]  # 82
    y1 = y[0] * w1[0] + y[1] * w1[1]  # 50
    x2 = x[0] * w2[0] + x[1] * w2[1]  # 18
    y2 = y[0] * w2[0] + y[1] * w2[1]  # 50
    check("SYNTHETIC: weighting (9,1) ranks X above Y (82 > 50)", x1 > y1)
    check("SYNTHETIC: weighting (1,9) ranks X below Y (18 < 50)", x2 < y2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run the offline exact test instead of live checks")
    args = ap.parse_args()

    if args.offline:
        offline_checks()
    else:
        live_checks()

    overall = all(ok for _, ok in RESULTS) and RESULTS
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
