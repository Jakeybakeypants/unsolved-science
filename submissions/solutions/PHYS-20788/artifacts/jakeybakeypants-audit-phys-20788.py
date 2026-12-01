#!/usr/bin/env python3.12
"""Spec audit artifact for PHYS-20788 (deterministic, stdlib only).

Catalog problem PHYS-20788 cites:
  O. C. Zienkiewicz, "Achievements and some unsolved problems of the
  finite element method", International Journal for Numerical Methods
  in Engineering (2000). DOI 10.1002/(sici)1097-0207(20000110/30)47:1/3<9::aid-nme793>3.0.co;2-p

Credit: all finite-element results and the achievements/problems survey
belong to the source author (O. C. Zienkiewicz) and the finite-element
community. This audit claims NO finite-element theorem, convergence
result, or error estimate. It checks only (a) bibliographic identity of
the catalog entry against Crossref/OpenAlex (live mode) and (b) whether
the catalog statement + verification criteria name a single checkable
target (offline mode), plus a clearly labeled SYNTHETIC boolean fixture
that proves the criterion-as-written cannot distinguish distinct
targets. Synthetic fixtures prove criterion failure only; they are not
evidence about any PDE, element, or norm.

Usage:
  python3.12 jakeybakeypants-audit-phys-20788.py            # live + offline
  python3.12 jakeybakeypants-audit-phys-20788.py --offline  # offline only

Exit code 0 iff OVERALL PASS, else 1.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

PROBLEM_ID = "PHYS-20788"
EXPECTED_TITLE = "Achievements and some unsolved problems of the finite element method"
EXPECTED_YEAR = 2000
EXPECTED_AUTHOR_FAMILY = "Zienkiewicz"
DOI_BARE = "10.1002/(sici)1097-0207(20000110/30)47:1/3<9::aid-nme793>3.0.co;2-p"
DOI_URL = "https://doi.org/" + DOI_BARE

# The DOI contains parentheses, a slash, angle brackets and a semicolon.
# Both APIs require percent-encoding; use quote(..., safe="") and report
# the exact URLs used.
DOI_QUOTED = urllib.parse.quote(DOI_BARE, safe="")
CROSSREF_URL = "https://api.crossref.org/works/" + DOI_QUOTED
OPENALEX_URL = "https://api.openalex.org/works/doi:" + DOI_QUOTED

EXPECTED_TIER = "tier1_formal"
EXPECTED_ADAPTER = "exact_numeric_verifier"
EXPECTED_CRITERIA = (
    "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
    "with zero approximation, submitted via reproducible PR."
)
EXPECTED_VERIFIER = "verifiers/pending/phys-20788"

# Transparent keyword lists for the "names no target" offline checks.
# Each list is checked against (statement + " " + criteria), lowercased.
# A PASS means the keyword set is absent, i.e. the catalog text names
# no PDE / element / norm / theorem-claim / enumerated problem.
PDE_KEYWORDS = [
    "poisson", "helmholtz", "stokes", "navier-stokes", "navier stokes",
    "laplace equation", "elliptic", "parabolic", "hyperbolic",
    "partial differential", "pde",
]
ELEMENT_KEYWORDS = [
    "p1 element", "p2 element", "q1 element", "morley", "argyris",
    "serendipity", "triangular element", "quadrilateral", "tetrahedral",
    "hexahedral", "lagrange element", "hermite element", "taylor-hood",
    "taylor hood", "c0 element", "c1 element",
]
NORM_KEYWORDS = [
    "h1 norm", "l2 norm", "energy norm", "sobolev", "broken norm",
    "mesh norm", "h^1", "l^2",
]
THEOREM_KEYWORDS = [
    "theorem", "lemma", "convergence rate", "error estimate",
    "a priori", "a posteriori", "inf-sup", "inf sup", "coercivity",
    "optimal order",
]
ENUMERATION_KEYWORDS = [
    "problem 1", "problem 2", "problem i", "problem ii",
    "(1)", "(2)", "first problem", "second problem",
]


class Checker:
    def __init__(self) -> None:
        self.results: list[tuple[str, bool, str]] = []

    def check(self, name: str, ok: bool, detail: str = "") -> bool:
        self.results.append((name, ok, detail))
        status = "PASS" if ok else "FAIL"
        line = f"{status}: {name}"
        if detail:
            line += f" -- {detail}"
        print(line)
        return ok

    def overall_ok(self) -> bool:
        return all(ok for _, ok, _ in self.results)


def find_shard() -> pathlib.Path | None:
    """Locate web/data/shards/physical-sciences.json from cwd or __file__."""
    candidates: list[pathlib.Path] = []
    here = pathlib.Path(__file__).resolve()
    for parent in [pathlib.Path.cwd(), *here.parents]:
        candidates.append(parent / "web" / "data" / "shards" / "physical-sciences.json")
    for c in candidates:
        if c.is_file():
            return c
    return None


def fetch_json(url: str, attempts: int = 4) -> dict:
    """GET JSON with retry on 429/5xx (Crossref rate-limits bursts)."""
    last_exc: Exception | None = None
    for i in range(attempts):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Muse-UnsolvedScience/1.0 (mailto:jakeybakeypants@example.com)",
                    "Accept": "application/json",
                },
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 500, 502, 503, 504) and i < attempts - 1:
                time.sleep(2 * (i + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_exc = exc
            if i < attempts - 1:
                time.sleep(2 * (i + 1))
                continue
            raise
    raise RuntimeError(f"fetch failed after {attempts} attempts: {last_exc!r}")


def normalize_title(t: str) -> str:
    return " ".join(t.strip().lower().split())


def live_checks(ck: Checker) -> None:
    print(f"DOI (bare): {DOI_BARE}")
    print(f"DOI URL: {DOI_URL}")
    print(f"Crossref URL used: {CROSSREF_URL}")
    print(f"OpenAlex URL used: {OPENALEX_URL}")

    crossref = fetch_json(CROSSREF_URL)
    msg = crossref.get("message", {})
    cr_titles = msg.get("title") or []
    cr_title = cr_titles[0] if cr_titles else ""
    cr_authors = msg.get("author") or []
    cr_families = [a.get("family", "") for a in cr_authors]
    issued = (msg.get("issued") or {}).get("date-parts") or [[None]]
    cr_year = issued[0][0] if issued and issued[0] else None
    print(f"Crossref title: {cr_title!r}")
    print(f"Crossref authors: {[(a.get('given'), a.get('family')) for a in cr_authors]}")
    print(f"Crossref year: {cr_year!r}")
    print(f"Crossref type: {msg.get('type')!r} container: {msg.get('container-title')!r}")
    ck.check(
        "live Crossref title matches catalog title",
        normalize_title(cr_title) == normalize_title(EXPECTED_TITLE),
        f"crossref={cr_title!r}",
    )
    ck.check(
        "live Crossref year matches catalog year 2000",
        cr_year == EXPECTED_YEAR,
        f"crossref_year={cr_year!r}",
    )
    ck.check(
        "live Crossref author includes Zienkiewicz (credit prior work)",
        EXPECTED_AUTHOR_FAMILY in cr_families,
        f"families={cr_families!r}",
    )

    openalex = fetch_json(OPENALEX_URL)
    oa_title = openalex.get("title") or openalex.get("display_name") or ""
    oa_year = openalex.get("publication_year")
    oa_authors = [
        (a.get("author") or {}).get("display_name", "")
        for a in (openalex.get("authorships") or [])
    ]
    print(f"OpenAlex title: {oa_title!r}")
    print(f"OpenAlex authors: {oa_authors}")
    print(f"OpenAlex year: {oa_year!r}")
    print(f"OpenAlex id: {openalex.get('id')!r} doi: {openalex.get('doi')!r}")
    ck.check(
        "live OpenAlex title matches catalog title",
        normalize_title(oa_title) == normalize_title(EXPECTED_TITLE),
        f"openalex={oa_title!r}",
    )
    ck.check(
        "live OpenAlex year matches catalog year 2000",
        oa_year == EXPECTED_YEAR,
        f"openalex_year={oa_year!r}",
    )
    ck.check(
        "live Crossref and OpenAlex titles agree with each other",
        normalize_title(cr_title) == normalize_title(oa_title) and cr_title != "",
        "title agreement",
    )
    ck.check(
        "live Crossref and OpenAlex years agree with each other",
        cr_year == oa_year == EXPECTED_YEAR,
        f"crossref={cr_year!r} openalex={oa_year!r}",
    )
    ck.check(
        "live OpenAlex author includes Zienkiewicz (credit prior work)",
        any(EXPECTED_AUTHOR_FAMILY in a for a in oa_authors),
        f"authors={oa_authors!r}",
    )


def offline_checks(ck: Checker) -> dict | None:
    shard = find_shard()
    if shard is None:
        ck.check("offline shard file found", False, "physical-sciences.json not found")
        return None
    print(f"Shard file: {shard}")
    data = json.loads(shard.read_text(encoding="utf-8"))
    entries = data if isinstance(data, list) else data.get("problems", [])
    entry = next((e for e in entries if e.get("id") == PROBLEM_ID), None)
    if entry is None:
        ck.check("offline catalog entry PHYS-20788 exists", False, "not found in shard")
        return None
    ck.check("offline catalog entry PHYS-20788 exists", True, f"id={entry.get('id')!r}")

    ver = entry.get("verification") or {}
    ck.check(
        "offline tier is tier1_formal",
        ver.get("tier") == EXPECTED_TIER,
        f"tier={ver.get('tier')!r}",
    )
    ck.check(
        "offline adapter is exact_numeric_verifier",
        ver.get("adapter") == EXPECTED_ADAPTER,
        f"adapter={ver.get('adapter')!r}",
    )
    ck.check(
        "offline criteria is the generic formal-proof/exact-verification text",
        ver.get("criteria") == EXPECTED_CRITERIA,
        f"criteria={ver.get('criteria')!r}",
    )
    ck.check(
        "offline verifier is pending (verifiers/pending/phys-20788)",
        ver.get("verifier_repo") == EXPECTED_VERIFIER,
        f"verifier_repo={ver.get('verifier_repo')!r}",
    )
    ck.check(
        "offline status is open with community_audit_needed",
        entry.get("status") == "open" and entry.get("spec_audit") == "community_audit_needed",
        f"status={entry.get('status')!r} spec_audit={entry.get('spec_audit')!r}",
    )
    ck.check(
        "offline catalog year is 2000",
        entry.get("publication_year") == EXPECTED_YEAR,
        f"publication_year={entry.get('publication_year')!r}",
    )
    ck.check(
        "offline catalog title matches live-verified title",
        normalize_title(entry.get("title", "")) == normalize_title(EXPECTED_TITLE),
        f"title={entry.get('title')!r}",
    )

    title_l = (entry.get("title") or "").lower()
    ck.check(
        "offline title is plural/survey: contains 'problems'",
        "problems" in title_l,
        f"title={entry.get('title')!r}",
    )
    ck.check(
        "offline title mixes achievements with open problems: contains 'achievements'",
        "achievements" in title_l,
        f"title={entry.get('title')!r}",
    )

    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    combined = (statement + " " + criteria).lower()
    print(f"Statement: {statement!r}")
    print(f"Criteria: {criteria!r}")
    ck.check(
        "offline statement is boilerplate naming no theorem (contains 'open frontier')",
        "open frontier" in statement.lower(),
        "boilerplate marker present",
    )
    for label, keywords in [
        ("PDE", PDE_KEYWORDS),
        ("finite element type", ELEMENT_KEYWORDS),
        ("norm", NORM_KEYWORDS),
        ("theorem/convergence/error claim", THEOREM_KEYWORDS),
        ("enumerated problem", ENUMERATION_KEYWORDS),
    ]:
        hits = [k for k in keywords if k in combined]
        ck.check(
            f"offline statement+criteria names no {label}",
            hits == [],
            f"searched {len(keywords)} keywords, hits={hits!r}",
        )
    # The catalog entry must also carry no structured target fields that
    # would pin down a single problem (keys checked transparently).
    target_keys = [
        k for k in entry.keys()
        if any(s in k.lower() for s in ("pde", "element", "norm", "theorem", "convergence"))
    ]
    ck.check(
        "offline entry has no structured PDE/element/norm/theorem key",
        target_keys == [],
        f"entry keys={sorted(entry.keys())!r} target_keys={target_keys!r}",
    )
    return entry


def criterion_as_written(has_proof_or_exact_verification: bool) -> bool:
    """Boolean model of the catalog criterion exactly as written.

    The criterion requires 'Formal proof (Lean 4 / Coq) or exact
    algebraic/numeric verification with zero approximation' but names
    no target statement, so satisfaction reduces to the single boolean
    'some proof/verification was supplied'. Any target passes.
    """
    return bool(has_proof_or_exact_verification)


def synthetic_checks(ck: Checker) -> None:
    print("SYNTHETIC FIXTURE (boolean model only; not a FEM result):")
    print("SYNTHETIC: distinct targets below are invented labels used solely")
    print("SYNTHETIC: to show the criterion-as-written cannot distinguish them.")
    fixtures = [
        (
            "SYNTHETIC A: re-proof of an already-achieved textbook FEM result "
            "(e.g. a standard convergence result) with a formal proof",
            True,
            True,
        ),
        (
            "SYNTHETIC B: formal proof for a different PDE/element/norm "
            "combination than any problem the survey lists as open",
            True,
            True,
        ),
        (
            "SYNTHETIC C: exact numeric verification of an unrelated "
            "algebraic identity, zero approximation",
            True,
            True,
        ),
        (
            "SYNTHETIC D (control): no proof and no exact verification",
            False,
            False,
        ),
    ]
    for label, supplied, expected_pass in fixtures:
        got = criterion_as_written(supplied)
        ck.check(
            f"synthetic fixture {label} -> criterion {'passes' if expected_pass else 'fails'} as written",
            got == expected_pass,
            f"supplied={supplied} criterion_result={got} expected={expected_pass}",
        )
    distinct_passing = sum(
        1 for _, supplied, exp in fixtures if exp and criterion_as_written(supplied)
    )
    ck.check(
        "synthetic fixture: >=3 distinct targets (incl. achieved-result re-proof) all pass as written",
        distinct_passing >= 3,
        f"distinct_passing={distinct_passing}",
    )
    ck.check(
        "synthetic fixture: no-proof control fails as written",
        criterion_as_written(False) is False,
        "control correctly rejected; failure is target-blindness, not vacuity",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PHYS-20788 spec audit artifact")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="skip live Crossref/OpenAlex queries; run offline + synthetic checks only",
    )
    args = parser.parse_args(argv)

    print(f"PHYS-20788 spec audit artifact (Muse, 2026-12-01)")
    print(f"Mode: {'offline' if args.offline else 'live+offline'}")
    print("Credit: O. C. Zienkiewicz (source author); no FEM result is claimed here.")
    print()

    ck = Checker()
    try:
        if not args.offline:
            live_checks(ck)
            print()
        offline_checks(ck)
        print()
        synthetic_checks(ck)
    except Exception as exc:  # network/parse failure must fail loudly
        print(f"FAIL: unexpected error -- {exc!r}")
        print("OVERALL FAIL")
        return 1

    print()
    if ck.overall_ok():
        print("OVERALL PASS")
        return 0
    print("OVERALL FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
