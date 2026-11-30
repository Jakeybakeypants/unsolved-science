#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20192.

Catalog entry SOC-20192 grades "'Grand Challenges' concept: a return of the
'big ideas' in science, technology and innovation policy?" (2016) as
tier3_hybrid_lab ("Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review") with a
pending verifier and a boilerplate statement that names no hypothesis, metric,
dataset, threshold, pass bar, protocol, or stage weighting.

Live mode (default): verifies the source identity (DOI 10.1504/ijfip.2016.078378,
exact title + year 2016) via Crossref and OpenAlex. At least one provider must
confirm; HTTP 429/404 from a provider is treated as SKIP.

Offline mode (--offline): checks the catalog record itself, then proves with
labeled SYNTHETIC exact-fraction fixtures that the literal criteria give
opposite verdicts under unstated bars (lenient vs strict pass bars, the
lab-vs-expert-review disjunction, and stage weighting).

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20192"
DOI = "10.1504/ijfip.2016.078378"
EXPECTED_TITLE = ("'Grand Challenges' concept: a return of the 'big ideas' in "
                  "science, technology and innovation policy?")
EXPECTED_YEAR = 2016
SHARD_REL = "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "effect size", "tolerance", "baseline",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population", "stage weighting", "assay",
    "control group", "seed",
]

CHECKS = []  # (name, ok, detail)


def record(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def find_catalog_record():
    """Locate the shard relative to this artifact (repo root is 4 levels up)."""
    here = Path(__file__).resolve()
    for parent in [here.parents[4], Path.cwd()]:
        shard = parent / SHARD_REL
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def catalog_checks():
    rec = find_catalog_record()
    record("catalog record found", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    record("title matches source paper", rec.get("title") == EXPECTED_TITLE,
           f"title={rec.get('title')!r}")
    record("publication_year is 2016", rec.get("publication_year") == EXPECTED_YEAR)
    record("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    record("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    record("verifier is pending",
           (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
           ver.get("verifier_repo", ""))
    record("criteria is the two-stage lab text",
           criteria == "Two-stage validation: reproducible in-silico / analytical "
                       "screening followed by experimental lab confirmation or "
                       "expert review.")
    record("verification object has zero pinning keys",
           set(ver.keys()) == {"adapter", "compute_runs_on", "criteria",
                               "tier", "verifier_repo"},
           f"keys={sorted(ver.keys())}")
    record("statement is boilerplate frontier text",
           statement.startswith("Peer-reviewed open frontier (2016,"))
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    record("statement+criteria name no pinning term", present == [],
           f"present={present}")
    record("entry flags community_audit_needed",
           rec.get("spec_audit") == "community_audit_needed")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    record("source URL is the DOI", src == f"https://doi.org/{DOI}", src)


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures: opposite verdicts under
    unstated bars, proving the literal criteria are not decidable."""
    print("--- SYNTHETIC fixtures (exact fractions, not real data) ---")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    # Same submission, opposite verdicts under unstated bars.
    s = (Fraction(7, 10), Fraction(3, 5))
    record("SYNTHETIC (7/10,3/5) passes lenient bars", two_stage(s, lenient))
    record("SYNTHETIC (7/10,3/5) fails strict bars", not two_stage(s, strict))

    # Controls behave identically under both bar sets.
    record("SYNTHETIC control (9/10,9/10) passes both",
           two_stage((Fraction(9, 10), Fraction(9, 10)), lenient)
           and two_stage((Fraction(9, 10), Fraction(9, 10)), strict))
    record("SYNTHETIC control (0,0) fails both",
           not two_stage((Fraction(0), Fraction(0)), lenient)
           and not two_stage((Fraction(0), Fraction(0)), strict))

    # The "lab confirmation OR expert review" disjunction flips the verdict.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= 1 and (lab >= 1 or expert >= 1)
    lab_required = screening >= 1 and lab >= 1
    record("SYNTHETIC expert-only passes OR-reading", or_reading)
    record("SYNTHETIC expert-only fails lab-required reading", not lab_required)

    # Unstated stage weighting flips the ranking of two submissions.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(pair, w):
        return w[0] * pair[0] + w[1] * pair[1]

    record("SYNTHETIC X>Y under weighting (9,1)",
           weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
           and weighted(x, (9, 1)) > weighted(y, (9, 1)),
           "82>50")
    record("SYNTHETIC X<Y under weighting (1,9)",
           weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
           and weighted(x, (1, 9)) < weighted(y, (1, 9)),
           "18<50")


def _get_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 "
                                     "(mailto:audit@example.org)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def _norm_title(t):
    return " ".join((t or "").split()).strip().lower()


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        msg = _get_json("https://api.crossref.org/works/"
                        + urllib.parse.quote(DOI, safe=""))["message"]
        titles = (msg.get("title") or [""]) + (msg.get("subtitle") or [""])
        title_ok = any(_norm_title(t) == _norm_title(EXPECTED_TITLE)
                       for t in titles)
        years = []
        for k in ("published", "published-print", "published-online",
                  "issued", "created"):
            dp = (msg.get(k) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        if title_ok and EXPECTED_YEAR in years:
            confirmed += 1
            record("Crossref exact title + year 2016", True, f"years={years}")
        else:
            failed += 1
            record("Crossref exact title + year 2016", False,
                   f"title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            record("Crossref reachable", False, f"HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        work = _get_json("https://api.openalex.org/works/https://doi.org/"
                         + urllib.parse.quote(DOI, safe=""))
        title_ok = _norm_title(work.get("title")) == _norm_title(EXPECTED_TITLE)
        year_ok = work.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            record("OpenAlex exact title + year 2016", True,
                   f"id={work.get('id')}")
        else:
            failed += 1
            record("OpenAlex exact title + year 2016", False,
                   f"title_ok={title_ok} year={work.get('publication_year')}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            record("OpenAlex reachable", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    record("at least one provider confirms identity",
           confirmed >= 1 and failed == 0,
           f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main(argv):
    offline = "--offline" in argv
    catalog_checks()
    synthetic_fixtures()
    if not offline:
        live_checks()
    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
