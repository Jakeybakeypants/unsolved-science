#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21043.

PHYS-21043 is cataloged as tier1_formal / exact_numeric_verifier with the
criterion "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR."
Its sole source (OpenAlex W2184191317) is a Ph.D. program poster/project
listing at NCAC, not a research claim: it states no theorem, conjecture,
equation, bound, or dataset that could be proved or verified. This
artifact demonstrates that the acceptance criterion is target-blind and
bar-free, so opposite verdicts are reachable under the criterion as
written.

Live mode (default): verifies the source identity against the OpenAlex
API (title + year + program-poster landing page). The work has no DOI,
so the Crossref check is skipped. HTTP 429/404/network errors are
treated as SKIP; at least one provider must confirm.

Offline mode (--offline): checks the catalog record itself and runs
exact-arithmetic SYNTHETIC fixtures (labeled synthetic; they make no
claim about accretion-disk physics) proving opposite verdicts under
unstated bars.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS"
on success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21043"
OPENALEX_WORK = "W2184191317"
EXPECTED_YEAR = 2011
TITLE_MARKERS = ("accretion disks", "ph.d. program at ncac")
POSTER_MARKER = "poster-doctorate.pdf"

PINNING_TERMS = (
    "accretion", "disk", "luminosity", "eddington", "theorem", "lemma",
    "conjecture", "hypothesis", "bound", "tolerance", "dataset",
    "metric", "equation", "definition", "assumption", "encoding",
    "refutation", "inequality", "quasar", "spectrum",
)


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science/1.0 (mailto:jakemba7@gmail.com)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    """Verify source identity via OpenAlex. Returns (ok, confirmed)."""
    confirmed = 0
    ok = True
    # OpenAlex: title + year + poster landing page.
    try:
        work = fetch_json(f"https://api.openalex.org/works/{OPENALEX_WORK}")
        title = (work.get("title") or "").lower()
        year = work.get("publication_year")
        loc = work.get("primary_location") or {}
        landing = (loc.get("landing_page_url") or "").lower()
        title_ok = all(m in title for m in TITLE_MARKERS)
        year_ok = year == EXPECTED_YEAR
        poster_ok = POSTER_MARKER in landing
        print(f"OpenAlex title match: {'PASS' if title_ok else 'FAIL'} ({work.get('title')!r})")
        print(f"OpenAlex year match: {'PASS' if year_ok else 'FAIL'} ({year})")
        print(f"OpenAlex landing page is doctorate-program poster: "
              f"{'PASS' if poster_ok else 'FAIL'} ({loc.get('landing_page_url')})")
        print(f"OpenAlex DOI: {work.get('doi')} (none expected -> Crossref SKIP)")
        if title_ok and year_ok and poster_ok:
            confirmed += 1
        else:
            ok = False
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ValueError) as exc:
        print(f"OpenAlex check SKIP ({exc})")
    # Crossref: work has no DOI, nothing to verify.
    print("Crossref check SKIP (work has no DOI)")
    print(f"providers confirmed: {confirmed}")
    return ok and confirmed >= 1


def catalog_record():
    script = Path(__file__).resolve()
    candidates = [
        script.parents[4] / "web/data/shards/physical-sciences.json",
        Path.cwd() / "web/data/shards/physical-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_check():
    ok = True

    def check(label, cond):
        nonlocal ok
        print(f"{label}: {'PASS' if cond else 'FAIL'}")
        ok = ok and cond

    rec = catalog_record()
    check("catalog record found", rec is not None)
    if rec is None:
        return False
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    title = rec.get("title") or ""

    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-21043")
    check("criteria demand formal proof / zero approximation",
          "Formal proof (Lean 4 / Coq)" in criteria and "zero approximation" in criteria)
    check("statement is boilerplate frontier text",
          statement.startswith("Peer-reviewed open frontier"))
    check("title is a Ph.D. program listing", "Ph.D. program at NCAC" in title)
    pinning_keys = [k for k in ver if k not in
                    ("tier", "adapter", "verifier_repo", "criteria", "compute_runs_on")]
    check("verification object has zero pinning keys", pinning_keys == [])
    haystack = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in haystack]
    check("statement+criteria name no pinning term", present == [])
    if present:
        print(f"  pinning terms present: {present}")

    # ---- SYNTHETIC fixtures (exact fractions; no physics claim) ----
    print("SYNTHETIC fixtures (exact arithmetic, labeled synthetic):")

    def verdict(score, bar):
        return score >= bar

    s = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", verdict(s, Fraction(1, 2)) is True)
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)",
          verdict(s, Fraction(7, 10)) is False)
    check("SYNTHETIC control 4/5 passes both bars",
          verdict(Fraction(4, 5), Fraction(1, 2)) and verdict(Fraction(4, 5), Fraction(7, 10)))
    check("SYNTHETIC control 0 fails both bars",
          not verdict(Fraction(0), Fraction(1, 2)) and not verdict(Fraction(0), Fraction(7, 10)))

    def literal_formal_criterion(proof):
        # The criterion as written asks only for "a formal proof"; it does
        # not name the statement to be proved, so any proof object passes.
        return proof is not None

    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_formal_criterion("proof-of-intended-target") is True)
    check("SYNTHETIC unrelated-lemma proof also passes (target-blind)",
          literal_formal_criterion("proof-of-unrelated-lemma") is True)
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_formal_criterion(None) is False)

    def weighted(x, w):
        return w * x[0] + (1 - w) * x[1]

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    check("SYNTHETIC rank X>Y under weighting 9/10 (82>50)",
          weighted(x, Fraction(9, 10)) * 10 == 82 and weighted(y, Fraction(9, 10)) * 10 == 50
          and weighted(x, Fraction(9, 10)) > weighted(y, Fraction(9, 10)))
    check("SYNTHETIC rank flips X<Y under weighting 1/10 (18<50)",
          weighted(x, Fraction(1, 10)) * 10 == 18 and weighted(y, Fraction(1, 10)) * 10 == 50
          and weighted(x, Fraction(1, 10)) < weighted(y, Fraction(1, 10)))

    return ok


def main():
    parser = argparse.ArgumentParser(description="PHYS-21043 spec-audit artifact")
    parser.add_argument("--offline", action="store_true",
                        help="run catalog checks + synthetic fixtures only")
    args = parser.parse_args()
    if args.offline:
        ok = offline_check()
    else:
        ok = live_check()
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
