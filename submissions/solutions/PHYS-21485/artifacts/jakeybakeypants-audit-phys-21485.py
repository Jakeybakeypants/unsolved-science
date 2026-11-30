#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21485.

Catalog entry PHYS-21485 grades "The refined Swampland Distance Conjecture in
Calabi-Yau moduli spaces" (2018; DOI 10.1007/jhep06(2018)052) as
tier1_formal / exact_numeric_verifier, demanding a formal proof or
zero-approximation numeric verification, while the entry's statement is
boilerplate, pins no statement/definitions/encoding/numeric target, and the
verifier is still pending. This artifact demonstrates that concrete failure:

  * live mode: verifies the source identity (title + year) via Crossref and
    OpenAlex (requires >=1 provider to confirm; HTTP 429/404 treated as SKIP);
  * offline mode: checks the catalog record itself, then proves with labeled
    SYNTHETIC exact-fraction fixtures that the literal criteria are
    target-blind and give opposite verdicts under unstated bars.

The synthetic fixtures are illustrative only; they measure no real submission.
The audit concerns the catalog entry's acceptance criteria, not the source
paper (a genuine physics paper about a named conjecture).

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21485"
DOI = "10.1007/jhep06(2018)052"
EXPECTED_TITLE = "The refined Swampland Distance Conjecture in Calabi-Yau moduli spaces"
EXPECTED_YEAR = 2018
SHARD_REL = Path("web") / "data" / "shards" / "physical-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
    "model", "dataset", "metric", "bound", "tolerance", "inequality",
    "encoding", "weighting", "threshold", "refutation", "statement",
    "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = ["swampland", "distance conjecture", "calabi-yau", "calabi", "moduli"]

RESULTS = []  # (status, name) with status in PASS/FAIL/SKIP


def record(status, name, detail=""):
    RESULTS.append((status, name))
    line = f"{status}: {name}"
    if detail:
        line += f" ({detail})"
    print(line)


def check(name, ok, detail=""):
    record("PASS" if ok else "FAIL", name, detail)
    return ok


def skip(name, reason):
    record("SKIP", name, reason)


def find_record():
    """Locate the catalog record by walking up from this file (then cwd)."""
    here = Path(__file__).resolve().parent
    for base in [here, *here.parents, Path.cwd()]:
        shard = base / SHARD_REL
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def catalog_checks():
    rec = find_record()
    if rec is None:
        skip("catalog record checks", f"{SHARD_REL} not found above artifact")
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog record id is PHYS-21485", rec.get("id") == PROBLEM_ID)
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/phys-21485",
        str(ver.get("verifier_repo")),
    )
    check(
        "criteria demand a formal proof",
        "formal proof" in criteria.lower() and "lean 4" in criteria.lower(),
    )
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(ver.keys())}",
    )
    present_pinning = [t for t in PINNING_TERMS if t in text]
    check(
        "statement+criteria name no pinning term",
        present_pinning == [],
        f"present={present_pinning}",
    )
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    check(
        "statement+criteria name no subject term (boilerplate statement)",
        present_subject == [],
        f"present={present_subject}",
    )
    check(
        "entry flags spec_audit community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
    )
    src_urls = [s.get("url", "") for s in (rec.get("sources") or [])]
    check("source URL carries the DOI", any(DOI in u for u in src_urls), str(src_urls))


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures (illustrative only)."""
    print("--- SYNTHETIC fixtures (exact fractions, illustrative only) ---")

    # Unstated numeric bar: the same score passes one bar, fails another.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    check(
        "SYNTHETIC control 4/5 passes both bars",
        Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10),
    )
    check(
        "SYNTHETIC control 0 fails both bars",
        Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10),
    )

    # Target-blindness: the literal criterion "a formal proof exists" does not
    # inspect WHICH statement was proved.
    def literal_formal_verdict(proof_target):
        return "PASS" if proof_target else "FAIL"

    intended = literal_formal_verdict("the pinned conjecture statement")
    unrelated = literal_formal_verdict("an unrelated lemma")
    check(
        "SYNTHETIC unrelated-lemma proof passes literal criterion identically to intended-target proof (target-blind)",
        intended == unrelated == "PASS",
    )
    check(
        "SYNTHETIC no-proof control fails literal criterion",
        literal_formal_verdict(None) == "FAIL",
    )

    # Unstated weighting rank flip.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (w[0] * pair[0] + w[1] * pair[1]) / (w[0] + w[1])

    xw1, yw1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    xw2, yw2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check(
        "SYNTHETIC weighting (9,1): X=41/50 outranks Y=1/2",
        xw1 == Fraction(41, 50) and yw1 == Fraction(1, 2) and xw1 > yw1,
    )
    check(
        "SYNTHETIC weighting (1,9): X=9/50 under-ranks Y=1/2 (rank flip)",
        xw2 == Fraction(9, 50) and yw2 == Fraction(1, 2) and xw2 < yw2,
    )


def norm_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", (t or "").lower())).strip()


def title_matches(got, expected):
    g, e = norm_title(got), norm_title(expected)
    return bool(g) and (g == e or g in e or e in g)


def year_matches(years):
    return any(isinstance(y, int) and abs(y - EXPECTED_YEAR) <= 1 for y in years)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "jakeybakeypants-audit-phys-21485/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = fetch_json(url).get("message") or {}
    except urllib.error.HTTPError as e:
        skip("Crossref source check", f"HTTP {e.code}")
        return "skip"
    except Exception as e:  # network etc.
        skip("Crossref source check", f"{type(e).__name__}: {e}")
        return "skip"
    titles = msg.get("title") or []
    got_title = titles[0] if titles else ""
    years = []
    for key in ("issued", "published", "published-print", "published-online", "created"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
        if parts and isinstance(parts[0], int):
            years.append(parts[0])
    ok = title_matches(got_title, EXPECTED_TITLE) and year_matches(years)
    check("Crossref confirms title+year", ok, f"title={got_title!r} years={years}")
    return "confirmed" if ok else "failed"


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        work = fetch_json(url)
    except urllib.error.HTTPError as e:
        skip("OpenAlex source check", f"HTTP {e.code}")
        return "skip"
    except Exception as e:
        skip("OpenAlex source check", f"{type(e).__name__}: {e}")
        return "skip"
    got_title = work.get("display_name") or work.get("title") or ""
    year = work.get("publication_year")
    ok = title_matches(got_title, EXPECTED_TITLE) and year_matches([year])
    check(
        "OpenAlex confirms title+year",
        ok,
        f"id={work.get('id')} title={got_title!r} year={year}",
    )
    return "confirmed" if ok else "failed"


def live_checks():
    outcomes = [crossref_check(), openalex_check()]
    confirmed = outcomes.count("confirmed")
    failed = outcomes.count("failed")
    skipped = outcomes.count("skip")
    print(f"providers: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms the source", confirmed >= 1)
    check("no provider contradicts the source", failed == 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true", help="skip live provider checks")
    args = ap.parse_args()

    catalog_checks()
    synthetic_fixtures()
    if not args.offline:
        live_checks()

    total = sum(1 for s, _ in RESULTS if s in ("PASS", "FAIL"))
    passed = sum(1 for s, _ in RESULTS if s == "PASS")
    failed = sum(1 for s, _ in RESULTS if s == "FAIL")
    if failed == 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks, {failed} failed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
