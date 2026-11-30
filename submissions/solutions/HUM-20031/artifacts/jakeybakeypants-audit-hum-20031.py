#!/usr/bin/env python3.12
"""Spec-audit artifact for HUM-20031 (Unsolved Science).

HUM-20031: "Do We Have the Structure of DNA Right? Aesthetic Assumptions,
Visual Conventions, and Unsolved Problems" (1996, DOI
10.1080/00043249.1996.10791739) — a humanities essay (Art Journal) on
aesthetic assumptions in DNA visualization, catalogued under Arts &
Humanities / History of Science & Technology.

Claim audited: the catalog grades this essay as tier3_hybrid_lab
(protocol_peer_review) whose criteria require "reproducible in-silico /
analytical screening followed by experimental lab confirmation or expert
review", yet the entry names no hypothesis, metric, dataset, protocol,
population, or threshold, and the verifier is pending
(verifiers/pending/hum-20031). The criterion therefore admits opposite
verdicts for the same submission.

Modes:
  (default)  Live check: Crossref + OpenAlex identity for the DOI.
  --offline  Exact catalog checks + labeled SYNTHETIC fixtures. No network.

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
"""

import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1080/00043249.1996.10791739"
CATALOG_TITLE = (
    "Do We Have the Structure of DNA Right? Aesthetic Assumptions, "
    "Visual Conventions, and Unsolved Problems"
)
EXPECTED_YEAR = 1996
PROBLEM_ID = "HUM-20031"

# Terms whose presence would pin the acceptance test. Their absence from
# statement+criteria is part of the audited failure.
PINNING_TERMS = [
    "hypothesis",
    "metric",
    "dataset",
    "sample size",
    "assay",
    "cohort",
    "threshold",
    "effect size",
    "protocol requires",
    "must exceed",
    "at least",
]


def repo_root() -> Path:
    # artifacts/ -> HUM-20031/ -> solutions/ -> submissions/ -> repo root
    return Path(__file__).resolve().parents[4]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": "muse-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check() -> bool:
    ok = True

    def check(label, cond, detail=""):
        nonlocal ok
        print(f"[{'PASS' if cond else 'FAIL'}] {label}" + (f" — {detail}" if detail else ""))
        ok = ok and bool(cond)

    crossref = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
    cr_titles = crossref.get("title") or []
    cr_title = cr_titles[0] if cr_titles else ""
    cr_year = ((crossref.get("issued") or {}).get("date-parts") or [[None]])[0][0]
    cr_container = (crossref.get("container-title") or [""])[0]
    # Crossref carries the short title (no subtitle); assert prefix honestly.
    check("Crossref title is prefix of catalog title",
          CATALOG_TITLE.startswith(cr_title) and len(cr_title) > 0, repr(cr_title))
    check("Crossref year == 1996", cr_year == EXPECTED_YEAR, str(cr_year))
    check("Crossref venue is Art Journal (humanities, not a lab journal)",
          cr_container == "Art Journal", repr(cr_container))

    openalex = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    oa_title = openalex.get("title") or ""
    oa_year = openalex.get("publication_year")
    check("OpenAlex title == catalog title", oa_title == CATALOG_TITLE, repr(oa_title))
    check("OpenAlex year == 1996", oa_year == EXPECTED_YEAR, str(oa_year))
    check("OpenAlex id present", bool(openalex.get("id")), str(openalex.get("id")))

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return ok


def load_catalog_entry() -> dict:
    shard = repo_root() / "web" / "data" / "shards" / "arts-humanities.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if (it.get("id") or "") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def offline_check() -> bool:
    ok = True

    def check(label, cond, detail=""):
        nonlocal ok
        print(f"[{'PASS' if cond else 'FAIL'}] {label}" + (f" — {detail}" if detail else ""))
        ok = ok and bool(cond)

    entry = load_catalog_entry()
    verification = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = verification.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("Catalog title matches audited source", entry.get("title") == CATALOG_TITLE)
    check("Domain is Arts & Humanities", entry.get("domain") == "Arts & Humanities",
          str(entry.get("domain")))
    check("Tier is tier3_hybrid_lab", verification.get("tier") == "tier3_hybrid_lab",
          str(verification.get("tier")))
    check("Adapter is protocol_peer_review",
          verification.get("adapter") == "protocol_peer_review",
          str(verification.get("adapter")))
    check("Criteria require lab confirmation", "lab confirmation" in criteria.lower(),
          criteria)
    check("Verifier is pending (verifiers/pending/hum-20031)",
          verification.get("verifier_repo") == "verifiers/pending/hum-20031",
          str(verification.get("verifier_repo")))
    check("Status is open", entry.get("status") == "open", str(entry.get("status")))

    absent = [t for t in PINNING_TERMS if t not in text]
    check("No pinning terms in statement+criteria (no hypothesis/metric/dataset/protocol/threshold)",
          len(absent) == len(PINNING_TERMS), f"absent={absent}")

    # --- SYNTHETIC fixture (labeled synthetic; not a claim about DNA) ---
    # Same hypothetical submission S: a historical argument that standard
    # DNA icons embed aesthetic assumptions, with expert endorsements but
    # no wet-lab experiment. Two readings of "lab confirmation or expert
    # review" give opposite verdicts because the entry never says which
    # stage-2 evidence suffices, nor any threshold.
    has_expert_review = True   # synthetic
    has_lab_confirmation = False  # synthetic: no lab test of a visual-convention claim
    reading_a_pass = has_expert_review or has_lab_confirmation  # "or" = either suffices
    reading_b_pass = has_expert_review and has_lab_confirmation  # two-stage = both required
    check("SYNTHETIC fixture: same submission passes Reading A (either suffices)",
          reading_a_pass is True)
    check("SYNTHETIC fixture: same submission fails Reading B (both required)",
          reading_b_pass is False)
    check("SYNTHETIC fixture: verdicts are opposite (criterion is ambiguous)",
          reading_a_pass != reading_b_pass)

    # Exact numeric analogue: an unstated threshold flips the verdict.
    score = Fraction(3, 5)  # synthetic evidence score
    check("SYNTHETIC fixture: score 3/5 beats weak threshold 1/2",
          score > Fraction(1, 2))
    check("SYNTHETIC fixture: score 3/5 loses to strong threshold 7/10",
          score < Fraction(7, 10))

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return ok


def main() -> int:
    if "--offline" in sys.argv[1:]:
        return 0 if offline_check() else 1
    return 0 if live_check() else 1


if __name__ == "__main__":
    raise SystemExit(main())
