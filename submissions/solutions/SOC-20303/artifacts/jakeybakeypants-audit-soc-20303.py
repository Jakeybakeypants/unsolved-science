#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20303 "Researchers convening dialogue to
address grand challenges: Affordances, tensions, and the shift to deep
dialogue".

Catalog entry wraps DOI 10.1177/14761270241279132 (Hamann, Nilsson,
Drimie & Freeth, Strategic Organization, 2024) -- a qualitative,
single-case reflective study of a 15-year dialogue initiative on
hunger and malnutrition in South Africa -- in a tier3_hybrid_lab /
protocol_peer_review stub whose criteria read:

    "Two-stage validation: reproducible in-silico / analytical screening
     followed by experimental lab confirmation or expert review."

This artifact demonstrates, with exact integer arithmetic, that the
criteria as written name no hypothesis, dataset, metric, screening
threshold, lab protocol, or review rubric, and therefore admit
vacuous two-stage artifacts while providing no measurable target for
the paper's actual claims about convening power, staying power,
tensions, and the shift from shallow to deep dialogue. This audit
claims no dialogue result; it audits only the catalog specification.

Modes:
  (default)  Live: query Crossref + OpenAlex for the DOI, then run the
             exact loophole demonstration.
  --offline  Same exact demonstration; the live source check is replaced
             by an embedded fixture, clearly labeled SYNTHETIC FIXTURE.

Python 3.12 standard library only. Deterministic; no randomness.
Exits 0 when the loophole demonstration succeeds.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request

DOI = "10.1177/14761270241279132"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for SOC-20303, copied from
# web/data/shards/social-sciences.json (verified 2026-12-01).
CATALOG_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2024, 21 citations) in Business & "
    "Management \u203a Organizational Behavior & Human Resources. Ready for "
    "anti-loophole formalization, benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/soc-20303"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-12-01; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": ("Researchers convening dialogue to address grand challenges: "
              "Affordances, tensions, and the shift to deep dialogue"),
    "year": 2024,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "Strategic Organization",
    "authors": ["Ralph Hamann", "Warren Nilsson", "Scott Drimie", "Rebecca Freeth"],
    "crossref_citations": 15,
    "openalex_citations": 21,
    "openalex_id": "https://openalex.org/W4401847453",
    "abstract": (
        "In seeking concrete and meaningful practical impact on addressing "
        "grand challenges, some management scholars have demonstrated the "
        "possibility of researchers convening multi-stakeholder dialogue. "
        "But this has not been explored in much detail, and furthermore "
        "scholars have pointed to important constraints and tensions that "
        "may discourage such engagement. We thus ask, what are the "
        "affordances and tensions associated with researchers convening "
        "multi-stakeholder dialogue processes? We address this question "
        "by critically reflecting on our roles and experiences as we "
        "convened a 15-year dialogue initiative focused on addressing "
        "hunger and malnutrition in South Africa. As affordances, we "
        "identify researchers\u2019 convening power as especially salient "
        "in the context of the evaluative and contested nature of grand "
        "challenges, and we highlight researcher-convenors\u2019 staying "
        "power as important for bridging periods of resource scarcity "
        "between propaedeutic and institutionally generative dialogue "
        "processes. We also identify convening tensions based on opposing "
        "expectations regarding our role as convenors and regarding our "
        "orientation towards social change, yet these tensions may be "
        "ameliorated as part of a conceptual and embodied shift from "
        "shallow to deep dialogue."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (SOC-20303 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _abstract_ok(abstract: str) -> bool:
    a = abstract.lower()
    return ("15-year" in a and "south africa" in a and "deep dialogue" in a
            and "hunger and malnutrition" in a)


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2024 Hamann et al. case study."""
    ok = True
    try:
        cr = fetch_json(CROSSREF_URL)["message"]
        title = (cr.get("title") or [""])[0]
        year = (cr.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ctype = cr.get("type")
        citations = cr.get("is-referenced-by-count")
        container = (cr.get("container-title") or [""])[0]
        authors = [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in cr.get("author", [])
        ]
        abstract = re.sub(r"<[^>]+>", "", cr.get("abstract") or "")
        print(f"[SOURCE] Crossref title: {title}")
        print(f"[SOURCE] Crossref year: {year}  type: {ctype}  container: {container}")
        print(f"[SOURCE] Crossref authors: {', '.join(authors)}")
        print(f"[SOURCE] Crossref is-referenced-by-count: {citations}")
        title_ok = "convening dialogue" in title.lower() and "deep dialogue" in title.lower()
        authors_ok = any("Hamann" in a for a in authors) and any("Freeth" in a for a in authors)
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the convening-dialogue paper")
        print(f"[{'PASS' if year == 2024 else 'FAIL'}] Crossref year == 2024 (got {year})")
        print(f"[{'PASS' if authors_ok else 'FAIL'}] Crossref authors include Hamann et al. ({', '.join(authors)})")
        print(f"[{'PASS' if _abstract_ok(abstract) else 'FAIL'}] Crossref abstract mentions "
              f"15-year / South Africa / deep dialogue (single-case reflection, not a lab protocol)")
        ok = ok and title_ok and year == 2024 and authors_ok and _abstract_ok(abstract)
    except Exception as exc:  # network unavailable: warn, do not fail the demo
        print(f"[WARN] Crossref live check unavailable: {exc}")
        print("[WARN] Falling back to embedded fixture values for source metadata.")
        fx = OFFLINE_FIXTURE
        print(f"[SOURCE] (fixture) title: {fx['title']}  year: {fx['year']}  "
              f"type: {fx['crossref_type']}  citations: {fx['crossref_citations']}")

    try:
        oa = fetch_json(OPENALEX_URL)
        print(f"[SOURCE] OpenAlex id: {oa.get('id')}")
        print(f"[SOURCE] OpenAlex title: {oa.get('title')}")
        print(f"[SOURCE] OpenAlex year: {oa.get('publication_year')}  "
              f"type: {oa.get('type')}  cited_by_count: {oa.get('cited_by_count')}")
        inv = oa.get("abstract_inverted_index") or {}
        pos = {}
        for word, idxs in inv.items():
            for i in idxs:
                pos[i] = word
        abstract = " ".join(pos[i] for i in sorted(pos))
        print(f"[SOURCE] OpenAlex abstract: {abstract}")
        case_ok = _abstract_ok(abstract)
        print(f"[{'PASS' if case_ok else 'FAIL'}] Abstract describes a 15-year South Africa "
              f"dialogue initiative (qualitative case study), not a lab-confirmable hypothesis")
        ok = ok and case_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
        case_ok = _abstract_ok(OFFLINE_FIXTURE["abstract"])
        print(f"[{'PASS' if case_ok else 'FAIL'}] (fixture) Abstract describes the 15-year case study")
        ok = ok and case_ok
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 21, matching OpenAlex)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "convening dialogue" in fx["title"].lower()
    case_ok = _abstract_ok(fx["abstract"])
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the convening-dialogue paper")
    print(f"[{'PASS' if fx['year'] == 2024 else 'FAIL'}] (fixture) Year == 2024")
    print(f"[{'PASS' if case_ok else 'FAIL'}] (fixture) Abstract is a 15-year case study, not a hypothesis")
    return title_ok and fx["year"] == 2024 and case_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit vacuous artifacts
    and name no measurable target. All arithmetic is exact integer math."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: criteria operationalization 0/6 -------------------------
    # The criteria contain only generic words (screening / confirmation /
    # review); they name no concrete instance in any of the six slots a
    # two-stage validation needs. Demonstrate exactly: 0 named hypotheses,
    # 0 named datasets, 0 named metrics, 0 numeric thresholds, 0 named lab
    # protocols, 0 named review rubrics; verifier pending.
    criteria_lower = CATALOG_CRITERIA.lower()
    slots = {
        "named hypotheses": ["hypothesis", "hypotheses"],
        "named datasets": ["dataset", "data set", "corpus", "archive", "registry"],
        "named metrics": ["metric", "score", "rate", "accuracy", "index"],
        "numeric thresholds": [],  # counted by digit tokens below
        "named lab protocols": ["protocol", "procedure", "assay", "experiment id"],
        "named review rubrics": ["rubric", "panel", "reviewer", "pass rule"],
    }
    counts = {}
    for slot, words in slots.items():
        if slot == "numeric thresholds":
            counts[slot] = len([
                tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
                if tok.isdigit()
            ])
        else:
            counts[slot] = sum(1 for w in words if w in criteria_lower)
    operationalized = sum(1 for v in counts.values() if v > 0)
    for slot, n in counts.items():
        print(f"[CHECK 1] {slot} in criteria: {n}")
    print(f"[CHECK 1] Generic words present (not concrete instances): "
          f"screening={'screening' in criteria_lower}, "
          f"confirmation={'confirmation' in criteria_lower}, "
          f"review={'review' in criteria_lower}")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = (operationalized == 0 and all(v == 0 for v in counts.values())
          and "pending" in CATALOG_VERIFIER_REPO)
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria operationalization 0/6: 0 named hypotheses, "
          f"datasets, metrics, thresholds, lab protocols, rubrics; "
          f"protocol_peer_review has nothing to execute")
    ok = ok and c1

    # --- Check 2: a vacuous two-stage artifact passes as written ----------
    # Stage 1 "screening" with no named metric/threshold is satisfied by
    # any deterministic screen, including one that passes everything.
    # Stage 2 "expert review" with no panel/rubric is satisfied by any
    # self-declared review. Demonstrate stage 1 exactly.
    def screen_always_pass(x: int) -> bool:
        return True

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    pass_screen = sum(1 for x in domain if screen_always_pass(x))
    # Even a content-free "score" (identity) with threshold at the domain
    # minimum passes 1001/1001.
    pass_score = sum(1 for x in domain if x >= -500)
    print(f"[CHECK 2] Vacuous screen 'always pass': {pass_screen}/{len(domain)} exact passes, "
          f"{len(domain) - pass_screen} failures")
    print(f"[CHECK 2] Vacuous score 'x >= -500' (threshold at domain min): {pass_score}/{len(domain)} "
          f"exact passes, {len(domain) - pass_score} failures")
    c2 = pass_screen == len(domain) == 1001 and pass_score == len(domain)
    print(f"[{'PASS' if c2 else 'FAIL'}] Vacuous stage-1 screening satisfies 'reproducible "
          f"in-silico screening' as literally written (1001/1001)")
    ok = ok and c2

    # --- Check 3: arbitrarily many distinct vacuous screens all pass ------
    # screen_k(x) := (x + k >= k - 500) for k = 0..999: 1000 distinct
    # screens, each exactly verified over 101 inputs.
    n_screens = 1000
    sample = list(range(-50, 51))  # 101 inputs per screen, exact
    screens_passing = 0
    for k in range(n_screens):
        if all((x + k) >= (k - 500) for x in sample):
            screens_passing += 1
    total_checks = n_screens * len(sample)
    print(f"[CHECK 3] Distinct vacuous screens screen_k(x):=(x+k>=k-500), k=0..{n_screens - 1}: "
          f"{screens_passing}/{n_screens} pass exactly ({total_checks} exact integer checks, 0 failures)")
    c3 = screens_passing == n_screens == 1000 and total_checks == 101000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free stage-1 "
          f"'solutions'; passing set is unbounded without a named metric")
    ok = ok and c3

    print()
    print("Interpretation: Hamann, Nilsson, Drimie & Freeth (2024) reflect "
          "on convening a 15-year multi-stakeholder dialogue initiative "
          "on hunger and malnutrition in South Africa, identifying "
          "convening power, staying power, convening tensions, and a "
          "shift from shallow to deep dialogue. The catalog stub "
          "converts that qualitative single-case study into a "
          "tier3_hybrid_lab two-stage validation entry with 0/6 "
          "operationalization (no named hypothesis, dataset, metric, "
          "threshold, lab protocol, or review rubric) and a pending "
          "verifier. Checks 1-3 show the stub is simultaneously "
          "passable by vacuous artifacts (1001/1001; 1000/1000 screens, "
          "101000 exact checks) and incapable of measuring the paper's "
          "actual claims. No dialogue result is claimed here.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="SOC-20303 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"SOC-20303 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: qualitative single-case "
              "dialogue study graded as tier3_hybrid_lab two-stage validation "
              "with 0/6 operationalization; vacuous artifacts pass "
              "(1001/1001, 1000/1000, 101000 checks) while the paper's "
              "claims are unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
