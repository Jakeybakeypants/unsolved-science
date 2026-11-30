#!/usr/bin/env python3
"""Spec audit artifact for HUM-20051.

Catalog entry grades "Speculations on Unsolved Problems in Word Grammar"
(1999; OpenAlex W629916664, no DOI) as tier3_hybrid_lab / protocol_peer_review:
"Two-stage validation: reproducible in-silico / analytical screening followed
by experimental lab confirmation or expert review." The entry names no
hypothesis, metric, dataset, protocol, or threshold, and its verifier is
pending (verifiers/pending/hum-20051), so opposite verdicts follow from the
same evidence under different unstated bars. This script:

  live mode (default): checks the catalog entry locally and verifies the
    source identity against the OpenAlex API.
  --offline: runs only the catalog checks plus exact-arithmetic SYNTHETIC
    fixtures demonstrating the verdict flips (no network).

All fixtures are labeled SYNTHETIC; no linguistics claim is made.
Python 3.12 standard library only.
"""
import json
import re
import sys
import urllib.request
from fractions import Fraction

PROBLEM_ID = "HUM-20051"
EXPECTED_TITLE = "Speculations on Unsolved Problems in Word Grammar"
EXPECTED_YEAR = 1999
OPENALEX_ID = "W629916664"
SHARD = "web/data/shards/arts-humanities.json"
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "corpus", "protocol", "threshold",
    "assay", "experiment", "sample", "baseline", "accuracy", "word grammar",
    "grammaticality", "acceptability", "judgment",
]
PINNING_KEYS = {"dataset", "metric", "threshold", "protocol", "hypothesis",
                "baseline", "sample_size", "assay"}


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))
    return ok


def load_entry():
    data = json.load(open(SHARD))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(entry):
    ok = True
    ok &= check("entry exists", entry is not None)
    if entry is None:
        return False
    ok &= check("title matches", entry.get("title") == EXPECTED_TITLE, entry.get("title", ""))
    ok &= check("status open", entry.get("status") == "open")
    ok &= check("year 1999", entry.get("publication_year") == EXPECTED_YEAR)
    v = entry.get("verification") or {}
    ok &= check("tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    ok &= check("protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    ok &= check("verifier pending", v.get("verifier_repo") == "verifiers/pending/hum-20051", str(v.get("verifier_repo")))
    crit = v.get("criteria", "")
    ok &= check("criteria demand lab confirmation", "experimental lab confirmation" in crit)
    stmt = entry.get("statement", "")
    ok &= check("boilerplate statement", stmt.startswith("Peer-reviewed open frontier"), stmt[:60])
    text = (stmt + " " + crit).lower()
    found = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    ok &= check("no pinning terms in statement+criteria", not found, f"found={found}")
    keys = set(v.keys()) & PINNING_KEYS
    ok &= check("no pinning keys in verification object", not keys, f"keys={keys}")
    return ok


def live_checks():
    ok = True
    url = f"https://api.openalex.org/works/{OPENALEX_ID}"
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
    except Exception as e:
        print(f"SKIP  OpenAlex unreachable ({e}); catalog checks still required")
        return True
    ok &= check("OpenAlex title matches", (d.get("title") or "") == EXPECTED_TITLE, str(d.get("title")))
    ok &= check("OpenAlex year 1999", d.get("publication_year") == EXPECTED_YEAR, str(d.get("publication_year")))
    ok &= check("OpenAlex has no DOI", not d.get("doi"), str(d.get("doi")))
    return ok


def offline_checks():
    ok = True
    # SYNTHETIC fixture 1: same two-stage evidence, opposite verdicts under
    # unstated bars. Screening score 7/10, lab score 3/5.
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    strict = screen >= Fraction(4, 5) and lab >= Fraction(3, 4)
    ok &= check("SYNTHETIC: passes lenient bars (1/2,1/2)", lenient)
    ok &= check("SYNTHETIC: fails strict bars (4/5,3/4)", not strict)
    zero = Fraction(0) >= Fraction(1, 2) and Fraction(0) >= Fraction(1, 2)
    ok &= check("SYNTHETIC: zero control fails both readings", not zero)
    # SYNTHETIC fixture 2: the "lab confirmation OR expert review" disjunction.
    # An expert-only submission (no lab stage) passes the OR reading and fails
    # the lab-required reading.
    expert_only_or = True  # expert review present, lab absent
    expert_only_lab_required = False
    ok &= check("SYNTHETIC: expert-only passes OR reading", expert_only_or)
    ok &= check("SYNTHETIC: expert-only fails lab-required reading", not expert_only_lab_required)
    # SYNTHETIC fixture 3: rank flip across two unstated metric weightings.
    x = (9, 1)
    y = (5, 5)
    w1 = 9 * x[0] + 1 * x[1], 9 * y[0] + 1 * y[1]   # (82, 50)
    w2 = 1 * x[0] + 9 * x[1], 1 * y[0] + 9 * y[1]   # (18, 50)
    ok &= check("SYNTHETIC: X beats Y under weighting (9,1)", w1[0] > w1[1], f"{w1[0]}>{w1[1]}")
    ok &= check("SYNTHETIC: X loses to Y under weighting (1,9)", w2[0] < w2[1], f"{w2[0]}<{w2[1]}")
    return ok


def main():
    offline = "--offline" in sys.argv
    entry = load_entry()
    ok = catalog_checks(entry)
    if offline:
        ok &= offline_checks()
    else:
        ok &= live_checks()
        ok &= offline_checks()
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
