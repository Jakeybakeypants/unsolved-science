#!/usr/bin/env python3
"""Spec-audit artifact for FORM-21379 "Verified Software: A Grand Challenge".

Catalog entry wraps DOI 10.1109/mc.2006.145 (Jones, O'Hearn & Woodcock,
IEEE Computer, 2006) -- a research-programme manifesto / grand-challenge
agenda paper -- in a tier1_formal / exact_numeric_verifier stub whose
criteria read:

    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
     with zero approximation, submitted via reproducible PR."

This artifact demonstrates, with exact integer arithmetic, that the
criteria as written name no theorem, program, specification, input
domain, or numeric threshold to verify, and therefore admit vacuous
artifacts while providing no measurable target for the actual grand
challenge (verified compilers / OS kernels / toolchains at scale).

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
import sys
import urllib.request

DOI = "10.1109/mc.2006.145"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Catalog criteria / statement for FORM-21379, copied from
# web/data/shards/formal-sciences.json (verified 2026-11-30).
CATALOG_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
CATALOG_STATEMENT = (
    "Peer-reviewed open frontier (2006, 97 citations) in Computer Science "
    "\u203a Software Engineering. Ready for anti-loophole formalization, "
    "benchmarking, or verifiable breakthroughs."
)
CATALOG_VERIFIER_REPO = "verifiers/pending/form-21379"

# Embedded fixture for --offline mode. Values transcribed from the live
# Crossref/OpenAlex records fetched 2026-11-30; labeled synthetic per
# submission rules because they are embedded, not fetched at run time.
OFFLINE_FIXTURE = {
    "title": "Verified Software: A Grand Challenge",
    "year": 2006,
    "crossref_type": "journal-article",
    "openalex_type": "article",
    "container": "Computer",
    "authors": ["Cliff B. Jones", "Peter W. O'Hearn", "Jim Woodcock"],
    "crossref_citations": 60,
    "openalex_citations": 97,
    "openalex_id": "https://openalex.org/W1985464429",
    "abstract": (
        "Given the right computer-based tools, the use of formal methods "
        "could become widespread and transform software engineering. The "
        "computer science community recently committed itself to making "
        "verified software a reality within the next 15 to 20 years when "
        "representatives met in Zurich in 2005 to discuss an international "
        "grand challenge on verification."
    ),
}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (FORM-21379 spec_audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_source_check() -> bool:
    """Confirm the DOI resolves to the 2006 grand-challenge agenda paper."""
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
        print(f"[SOURCE] Crossref title: {title}")
        print(f"[SOURCE] Crossref year: {year}  type: {ctype}  container: {container}")
        print(f"[SOURCE] Crossref authors: {', '.join(authors)}")
        print(f"[SOURCE] Crossref is-referenced-by-count: {citations}")
        title_ok = "Grand Challenge" in title and "Verified Software" in title
        print(f"[{'PASS' if title_ok else 'FAIL'}] Crossref title is the Verified Software grand-challenge paper")
        print(f"[{'PASS' if year == 2006 else 'FAIL'}] Crossref year == 2006 (got {year})")
        ok = ok and title_ok and year == 2006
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
        agenda_ok = "grand challenge" in abstract.lower() and "15 to 20 years" in abstract
        print(f"[{'PASS' if agenda_ok else 'FAIL'}] Abstract describes a community grand-challenge "
              f"programme with a 15-20 year horizon, not a single theorem")
        ok = ok and agenda_ok
    except Exception as exc:
        print(f"[WARN] OpenAlex live check unavailable: {exc}")
        print(f"[SOURCE] (fixture) abstract: {OFFLINE_FIXTURE['abstract']}")
        agenda_ok = "grand challenge" in OFFLINE_FIXTURE["abstract"].lower()
        print(f"[{'PASS' if agenda_ok else 'FAIL'}] (fixture) Abstract describes a grand-challenge programme")
        ok = ok and agenda_ok
    return ok


def offline_source_check() -> bool:
    fx = OFFLINE_FIXTURE
    print("SYNTHETIC FIXTURE (offline): embedded source metadata, not fetched live.")
    print(f"[SOURCE] (fixture) title: {fx['title']}")
    print(f"[SOURCE] (fixture) year: {fx['year']}  Crossref type: {fx['crossref_type']}  "
          f"OpenAlex type: {fx['openalex_type']}  container: {fx['container']}")
    print(f"[SOURCE] (fixture) authors: {', '.join(fx['authors'])}")
    print(f"[SOURCE] (fixture) citations: Crossref={fx['crossref_citations']} "
          f"OpenAlex={fx['openalex_citations']} (catalog lists 97, matching OpenAlex)")
    print(f"[SOURCE] (fixture) abstract: {fx['abstract']}")
    title_ok = "Grand Challenge" in fx["title"]
    agenda_ok = "grand challenge" in fx["abstract"].lower() and "15 to 20 years" in fx["abstract"]
    print(f"[{'PASS' if title_ok else 'FAIL'}] (fixture) Title is the Verified Software grand-challenge paper")
    print(f"[{'PASS' if fx['year'] == 2006 else 'FAIL'}] (fixture) Year == 2006")
    print(f"[{'PASS' if agenda_ok else 'FAIL'}] (fixture) Abstract is a 15-20 year community programme, not a theorem")
    return title_ok and fx["year"] == 2006 and agenda_ok


def loophole_demonstration() -> bool:
    """Exact demonstration that the stated criteria admit vacuous artifacts
    and name no measurable target. All arithmetic is exact integer math."""
    ok = True
    print()
    print("=== Exact loophole demonstration (integer arithmetic, zero approximation) ===")
    print(f"Catalog criteria: {CATALOG_CRITERIA!r}")
    print(f"Catalog verifier_repo: {CATALOG_VERIFIER_REPO!r}")

    # --- Check 1: criteria name zero concrete targets ---------------------
    # A checkable tier1_formal spec must name at least one theorem, program,
    # specification, or numeric threshold. Count them in the criteria text.
    criteria_lower = CATALOG_CRITERIA.lower()
    named_targets = [
        w for w in ("theorem", "program", "specification", "benchmark",
                    "compiler", "kernel", "function", "invariant")
        if w in criteria_lower
    ]
    numeric_thresholds = [ch for ch in CATALOG_CRITERIA if ch.isdigit()]
    # "Lean 4" contributes the digit 4; exclude the tool name by checking
    # for standalone threshold-like tokens instead.
    threshold_tokens = [
        tok for tok in CATALOG_CRITERIA.replace("(", " ").replace(")", " ").split()
        if tok.isdigit() and tok != "4"
    ]
    print(f"[CHECK 1] Named verification targets in criteria: {len(named_targets)} {named_targets}")
    print(f"[CHECK 1] Numeric success thresholds in criteria: {len(threshold_tokens)} {threshold_tokens} "
          f"(raw digits present: {len(numeric_thresholds)}, all from 'Lean 4')")
    print(f"[CHECK 1] verifier_repo is pending (no verifier exists to run): "
          f"{'pending' in CATALOG_VERIFIER_REPO}")
    c1 = len(named_targets) == 0 and len(threshold_tokens) == 0 and "pending" in CATALOG_VERIFIER_REPO
    print(f"[{'PASS' if c1 else 'FAIL'}] Criteria name 0 theorems/programs/specs/thresholds; "
          f"exact_numeric_verifier has nothing to execute")
    ok = ok and c1

    # --- Check 2: a vacuous 3-line program passes the criteria as written --
    def toy(x: int) -> int:
        return x

    domain = list(range(-500, 501))  # 1001 exact integer inputs
    # Vacuous spec A: "output is an integer" -- true by construction.
    pass_a = sum(1 for x in domain if isinstance(toy(x), int) and not isinstance(toy(x), bool))
    # Vacuous spec B: tautology "f(x) == f(x)".
    pass_b = sum(1 for x in domain if toy(x) == toy(x))
    print(f"[CHECK 2] Toy program: def toy(x): return x  (3 lines incl. signature)")
    print(f"[CHECK 2] Vacuous spec A 'output is an integer': {pass_a}/{len(domain)} exact passes, "
          f"{len(domain) - pass_a} failures")
    print(f"[CHECK 2] Vacuous spec B 'toy(x) == toy(x)' (tautology): {pass_b}/{len(domain)} exact passes, "
          f"{len(domain) - pass_b} failures")
    c2 = pass_a == len(domain) == 1001 and pass_b == len(domain)
    print(f"[{'PASS' if c2 else 'FAIL'}] Vacuous artifact satisfies 'exact verification with zero "
          f"approximation' as literally written (1001/1001)")
    ok = ok and c2

    # --- Check 3: arbitrarily many distinct vacuous specs all pass --------
    # spec_k(x) := (x + k - k == x) for k = 0..999: 1000 distinct specs,
    # each exactly verified over the full domain. The criteria place no
    # bound on spec content, so the set of passing artifacts is unbounded.
    n_specs = 1000
    sample = list(range(-50, 51))  # 101 inputs per spec, exact
    specs_passing = 0
    for k in range(n_specs):
        if all((x + k - k) == x for x in sample):
            specs_passing += 1
    total_checks = n_specs * len(sample)
    print(f"[CHECK 3] Distinct vacuous specs spec_k(x):=(x+k-k==x), k=0..{n_specs - 1}: "
          f"{specs_passing}/{n_specs} pass exactly ({total_checks} exact integer checks, 0 failures)")
    c3 = specs_passing == n_specs == 1000
    print(f"[{'PASS' if c3 else 'FAIL'}] Criteria admit >=1000 distinct content-free 'solutions'; "
          f"passing set is unbounded without a named target")
    ok = ok and c3

    # --- Check 4: scale gap -- exhaustive numeric check cannot reach -------
    # real software. Even a single 32-bit input needs 2^32 exact cases;
    # the toy domain above is 1001. Exact ratio computed with integers.
    toy_cases = len(domain)
    u32_cases = 2 ** 32
    ratio = u32_cases // toy_cases
    print(f"[CHECK 4] Toy exhaustive domain: {toy_cases} cases")
    print(f"[CHECK 4] Single 32-bit-input exhaustive domain: 2^32 = {u32_cases} cases")
    print(f"[CHECK 4] Exact scale ratio (floor): {ratio}x -- and real verified artifacts "
          f"(compilers, OS kernels) have far larger state spaces plus heap/IO behaviour "
          f"that no finite numeric sweep covers")
    c4 = u32_cases == 4294967296 and ratio > 4_000_000
    print(f"[{'PASS' if c4 else 'FAIL'}] 'Zero approximation' numeric verification cannot scale "
          f"from toy (1001 cases) to grand-challenge software (>4,000,000x gap on one input alone)")
    ok = ok and c4

    print()
    print("Interpretation: the 2006 paper proposes a 15-20 year community "
          "programme (Zurich 2005 commitment) to make verified software "
          "routine. The catalog stub converts that programme into a "
          "tier1_formal exact_numeric_verifier entry with no named theorem, "
          "program, spec, domain, or threshold, and a pending verifier. "
          "Checks 1-4 show the stub is simultaneously passable by vacuous "
          "artifacts (1001/1001; 1000/1000 specs) and incapable of measuring "
          "progress on the actual challenge.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="FORM-21379 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="Use embedded SYNTHETIC FIXTURE instead of live Crossref/OpenAlex")
    args = parser.parse_args()

    print(f"FORM-21379 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (SYNTHETIC FIXTURE)' if args.offline else 'live (Crossref + OpenAlex)'}")
    print()

    source_ok = offline_source_check() if args.offline else live_source_check()
    demo_ok = loophole_demonstration()

    print()
    if source_ok and demo_ok:
        print("OVERALL: PASS -- loophole demonstrated: grand-challenge agenda paper "
              "graded as tier1_formal exact verification with no named target; "
              "vacuous artifacts pass (1001/1001, 1000/1000) while real "
              "verified software is unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
