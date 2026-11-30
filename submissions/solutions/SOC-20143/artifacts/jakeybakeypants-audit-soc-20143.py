#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20143 (Unsolved Science).

SOC-20143: "Towards a renaissance in international business research?
Big questions, grand challenges, and the future of IB scholarship"
(Journal of International Business Studies, 2017,
DOI 10.1057/s41267-017-0102-z).

Claim audited: the catalog grades this editorial/agenda paper as
tier3_hybrid_lab / protocol_peer_review requiring "reproducible
in-silico / analytical screening followed by experimental lab
confirmation or expert review", while naming no hypothesis,
population, intervention, metric, dataset, protocol, or threshold,
with a pending verifier. The criterion as written therefore admits
opposite verdicts for the same submission.

Modes:
  (default)  Live: Crossref + OpenAlex identity checks for the DOI.
  --offline  Exact: catalog-text checks + labeled SYNTHETIC fixture
             proving opposite verdicts with exact fractions.

Python 3.12 standard library only. Deterministic. Synthetic fixtures
are labeled SYNTHETIC and prove nothing about international-business
scholarship; they only exercise the acceptance criterion as written.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1057/s41267-017-0102-z"
EXPECTED_TITLE = (
    "Towards a renaissance in international business research? "
    "Big questions, grand challenges, and the future of IB scholarship"
)
EXPECTED_YEAR = 2017
PROBLEM_ID = "SOC-20143"


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def live_checks():
    ok = True
    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        cr_title = (cr.get("title") or [""])[0]
        cr_year = cr["published"]["date-parts"][0][0]
        cr_ok = cr_title == EXPECTED_TITLE and cr_year == EXPECTED_YEAR
        print(f"Crossref title: {cr_title!r}, year {cr_year} -> "
              f"{'PASS' if cr_ok else 'FAIL'}")
        ok = ok and cr_ok
    except Exception as exc:  # noqa: BLE001
        print(f"Crossref check FAIL: {exc}")
        ok = False
        cr_title = None
    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        oa_title = oa.get("title")
        oa_year = oa.get("publication_year")
        oa_ok = oa_title == EXPECTED_TITLE and oa_year == EXPECTED_YEAR
        print(f"OpenAlex title: {oa_title!r}, year {oa_year} -> "
              f"{'PASS' if oa_ok else 'FAIL'}")
        ok = ok and oa_ok
        if cr_title is not None:
            agree = cr_title == oa_title
            print(f"Crossref/OpenAlex titles agree: {'PASS' if agree else 'FAIL'}")
            ok = ok and agree
    except Exception as exc:  # noqa: BLE001
        print(f"OpenAlex check FAIL: {exc}")
        ok = False
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def load_catalog_entry():
    # Walk up from this file to the worktree root, then read the shard.
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "social-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
            raise SystemExit(f"{PROBLEM_ID} not found in {shard}")
    raise SystemExit("social-sciences shard not found above artifact")


def offline_checks():
    ok = True

    def check(label, cond):
        nonlocal ok
        print(f"{label}: {'PASS' if cond else 'FAIL'}")
        ok = ok and cond

    entry = load_catalog_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog title matches source title",
          entry.get("title") == EXPECTED_TITLE)
    check("catalog year is 2017", entry.get("publication_year") == EXPECTED_YEAR)
    check("status is open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review")
    check("criteria require lab confirmation",
          "lab confirmation" in criteria.lower())
    check("criteria allow expert review as alternative branch",
          "expert review" in criteria.lower())
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20143")

    # No pinned empirical task: none of these task-defining terms appear
    # in the statement or criteria.
    pinned_terms = [
        "hypothesis", "dataset", "metric", "protocol", "population",
        "intervention", "threshold", "sample size", "effect size",
        "p-value", "falsif", "variable", "cohort", "randomi",
    ]
    present = [t for t in pinned_terms if t in text]
    check(f"no pinned-task terms in statement+criteria (found: {present})",
          present == [])

    # No pinning keys on the entry or verification block.
    pinning_keys = {"hypothesis", "dataset", "metric", "protocol",
                    "population", "intervention", "threshold", "seed"}
    found_keys = (set(entry) | set(ver)) & pinning_keys
    check(f"no pinning keys on entry/verification (found: {sorted(found_keys)})",
          found_keys == set())

    # SYNTHETIC fixture (labeled synthetic; not IB scholarship):
    # One fixed synthetic study outcome, two readings of the criterion.
    # Reading L (lenient lab threshold 1/2): 4/7 > 1/2 -> PASS.
    # Reading S (strict lab threshold 3/5): 4/7 < 3/5 -> FAIL.
    # The catalog states no threshold, so both readings comply with
    # the text as written; the same submission gets opposite verdicts.
    outcome = Fraction(4, 7)
    lenient = Fraction(1, 2)
    strict = Fraction(3, 5)
    verdict_lenient = outcome > lenient
    verdict_strict = outcome > strict
    print(f"SYNTHETIC fixture: outcome 4/7 vs lenient 1/2 -> "
          f"{'PASS' if verdict_lenient else 'FAIL'}; vs strict 3/5 -> "
          f"{'PASS' if verdict_strict else 'FAIL'}")
    check("SYNTHETIC opposite verdicts under two compliant readings",
          verdict_lenient is True and verdict_strict is False)

    # SYNTHETIC disjunction fixture: criteria read "lab confirmation
    # OR expert review". A submission with expert approval but no lab
    # result passes via the OR branch while failing the lab branch.
    lab_done = False
    expert_approved = True
    via_or = lab_done or expert_approved
    via_lab_only = lab_done
    print(f"SYNTHETIC disjunction: lab_done={lab_done}, "
          f"expert_approved={expert_approved} -> OR-branch "
          f"{'PASS' if via_or else 'FAIL'}, lab-only "
          f"{'PASS' if via_lab_only else 'FAIL'}")
    check("SYNTHETIC OR-branch admits what lab branch rejects",
          via_or is True and via_lab_only is False)

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv[1:]:
        sys.exit(offline_checks())
    sys.exit(live_checks())
