#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20230 (Unsolved Science).

Catalog entry SOC-20230 grades the paper "We are all pattern makers! How a
flat ontology connects organizational routines and grand challenges" (2024,
DOI 10.1177/14761270231215685) as tier3_hybrid_lab / protocol_peer_review,
with criteria demanding two-stage validation (in-silico/analytical screening
followed by experimental lab confirmation or expert review). The entry's
statement is boilerplate and names no hypothesis, metric, dataset, threshold,
pass bar, protocol, or stage weighting, and the verifier is pending
(verifiers/pending/soc-20230).

This artifact demonstrates the concrete failure:
  * live mode: verifies the source identity (title + year) via Crossref and
    OpenAlex (at least one provider must confirm; HTTP 429/404 -> SKIP).
  * offline mode: checks the catalog record itself, then uses labeled
    SYNTHETIC exact-fraction fixtures to show that the literal criteria give
    opposite verdicts under unstated pass bars, that the lab-vs-expert-review
    disjunction flips verdicts, and that unstated stage weightings flip
    rankings.

The synthetic fixtures are illustrative only: they are not measurements of
the paper's content and make no claim about organizational routines or
grand challenges. The audit concerns the catalog entry, not the paper.

Usage:
    python3.12 jakeybakeypants-audit-soc-20230.py [--offline]

Exit code 0 and "OVERALL: PASS" on success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20230"
DOI = "10.1177/14761270231215685"
EXPECTED_TITLE = (
    "We are all pattern makers! How a flat ontology connects "
    "organizational routines and grand challenges"
)
EXPECTED_YEAR = 2024
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20230"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
SHARD = Path(__file__).resolve().parents[4] / "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population",
]
SUBJECT_TERMS = [
    "pattern maker", "flat ontology", "organizational routine",
    "grand challenge",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    mark = "PASS" if ok else "FAIL"
    suffix = f" -- {detail}" if detail else ""
    print(f"[{mark}] {name}{suffix}")
    return bool(ok)


def normalize_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    check("catalog record found", rec is not None)
    if rec is None:
        return
    check("title matches expected source title",
          normalize_title(rec.get("title")) == normalize_title(EXPECTED_TITLE),
          repr(rec.get("title")))
    check("status is open", rec.get("status") == "open", repr(rec.get("status")))
    check("publication_year is 2024",
          rec.get("publication_year") == EXPECTED_YEAR,
          repr(rec.get("publication_year")))
    check("entry flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          repr(rec.get("spec_audit")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL carries the DOI", DOI in src, src)
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER, repr(ver.get("tier")))
    check("adapter is protocol_peer_review",
          ver.get("adapter") == EXPECTED_ADAPTER, repr(ver.get("adapter")))
    check("verifier is pending",
          ver.get("verifier_repo") == EXPECTED_VERIFIER, repr(ver.get("verifier_repo")))
    check("criteria match tier3 two-stage text",
          ver.get("criteria") == EXPECTED_CRITERIA, repr(ver.get("criteria")))
    statement = rec.get("statement") or ""
    check("statement is boilerplate frontier text",
          statement.startswith("Peer-reviewed open frontier"), repr(statement[:60]))
    check("verification object has zero pinning keys",
          set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          repr(sorted(ver.keys())))
    text = (statement + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS
               if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning terms", present == [],
          f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS
                    if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no subject terms", present_subj == [],
          f"present={present_subj}")


def fixture_checks():
    # SYNTHETIC fixtures (exact fractions). Illustrative only; not data about
    # the paper. They prove the literal criteria are not decidable as stated.
    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    mid = (Fraction(7, 10), Fraction(3, 5))          # SYNTHETIC stage scores
    lenient = (Fraction(1, 2), Fraction(1, 2))       # SYNTHETIC unstated bars
    strict = (Fraction(4, 5), Fraction(3, 4))        # SYNTHETIC unstated bars
    check("SYNTHETIC mid scores pass lenient bars", two_stage(mid, lenient))
    check("SYNTHETIC mid scores fail strict bars", not two_stage(mid, strict))
    high = (Fraction(9, 10), Fraction(9, 10))        # SYNTHETIC control
    zero = (Fraction(0), Fraction(0))                # SYNTHETIC control
    check("SYNTHETIC high control passes both bars",
          two_stage(high, lenient) and two_stage(high, strict))
    check("SYNTHETIC zero control fails both bars",
          not two_stage(zero, lenient) and not two_stage(zero, strict))

    # The criteria's "lab confirmation OR expert review" disjunction: an
    # expert-only submission (screening=1, lab=0, expert=1) passes under the
    # OR-reading but fails under a lab-required reading.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_reading = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only passes OR-reading", or_reading)
    check("SYNTHETIC expert-only fails lab-required reading", not lab_reading)

    # Unstated stage weighting flips rankings.
    x = (Fraction(9, 10), Fraction(1, 10))           # SYNTHETIC submission X
    y = (Fraction(1, 2), Fraction(1, 2))             # SYNTHETIC submission Y

    def weighted(s, w):
        return (w[0] * s[0] + w[1] * s[1]) / (w[0] + w[1])

    check("SYNTHETIC rank flip under weighting (9,1): X>Y",
          weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip under weighting (1,9): X<Y",
          weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def http_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:none)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_check():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        msg = http_json(url).get("message", {})
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code}"
        return "FAIL", f"Crossref HTTP {e.code}"
    except Exception as e:  # network etc.
        return "SKIP", f"Crossref error: {e}"
    titles = msg.get("title") or []
    title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
    years = []
    for key in ("issued", "published", "published-print", "published-online", "created"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
        if parts and parts[0]:
            years.append(int(parts[0]))
    year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    if title_ok and year_ok:
        return "CONFIRMED", f"title match, years={years}"
    return "FAIL", f"title_ok={title_ok} years={years}"


def openalex_check():
    url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        work = http_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code}"
        return "FAIL", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex error: {e}"
    title_ok = normalize_title(work.get("display_name")) == normalize_title(EXPECTED_TITLE)
    year = work.get("publication_year")
    year_ok = year is not None and abs(int(year) - EXPECTED_YEAR) <= 1
    if title_ok and year_ok:
        return "CONFIRMED", f"{work.get('id')} title match, year={year}"
    return "FAIL", f"title_ok={title_ok} year={year}"


def live_checks():
    confirmed = skipped = failed = 0
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        status, detail = fn()
        if status == "CONFIRMED":
            confirmed += 1
        elif status == "SKIP":
            skipped += 1
        else:
            failed += 1
        check(f"live {name} source check ({status})", status != "FAIL", detail)
    check("at least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    offline = "--offline" in sys.argv[1:]
    rec = load_record()
    catalog_checks(rec)
    if offline:
        fixture_checks()
    else:
        live_checks()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
