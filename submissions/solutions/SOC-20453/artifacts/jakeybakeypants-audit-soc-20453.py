#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20453.

Problem: SOC-20453 -- "Making Open Educational Practices real. The case of
'The Grand Challenge 2020'" (2020, DOI 10.20368/1971-8829/1135374).

Audit finding: the catalog entry grades this open-educational-practices
case-study paper as tier3_hybrid_lab / protocol_peer_review, demanding
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review", but the entry
names no hypothesis, metric, dataset, threshold, pass bar, or protocol, and
its verifier is still verifiers/pending/soc-20453. The verdict of any
submission therefore depends entirely on unstated choices: the pass bars for
each stage, whether the lab stage is required or optional (the
"or expert review" disjunction), and how the two stages are weighted.

Modes:
  (default) live source check: verify the DOI's title and year against
      Crossref and OpenAlex. At least one provider must confirm; HTTP
      429/404 are treated as SKIP.
  --offline: catalog checks against the shard record plus labeled
      SYNTHETIC exact-fraction fixtures demonstrating opposite verdicts
      under unstated bars/disjunction readings/stage weightings.

Python 3.12 standard library only. No claim is made about the source
paper's subject matter; this audits the catalog entry's specification.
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

PROBLEM_ID = "SOC-20453"
DOI = "10.20368/1971-8829/1135374"
EXPECTED_YEAR = 2020
EXPECTED_TITLE = "Making Open Educational Practices real. The case of \u201cThe Grand Challenge 2020\u201d"

USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"

checks_run = 0
checks_passed = 0


def check(name, ok, detail=""):
    global checks_run, checks_passed
    checks_run += 1
    if ok:
        checks_passed += 1
        print(f"  [PASS] {name}")
    else:
        print(f"  [FAIL] {name} {detail}")
    return ok


def normalize_title(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    print("== Live source check ==")
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    quoted = urllib.parse.quote(DOI, safe="")
    url = f"https://api.crossref.org/works/{quoted}"
    try:
        data = fetch_json(url)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            print(f"  [CONFIRMED] Crossref: title match, years={years}")
        else:
            failed += 1
            print(f"  [MISMATCH] Crossref: title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"  [SKIP] Crossref: HTTP {exc.code}")
        else:
            failed += 1
            print(f"  [ERROR] Crossref: HTTP {exc.code}")
    except Exception as exc:  # network etc.
        skipped += 1
        print(f"  [SKIP] Crossref: {type(exc).__name__}: {exc}")

    # OpenAlex
    oa_url = "https://api.openalex.org/works/doi:" + DOI
    try:
        data = fetch_json(oa_url)
        title = data.get("title") or data.get("display_name") or ""
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year = data.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(f"  [CONFIRMED] OpenAlex ({data.get('id')}): title match, year={year}")
        else:
            failed += 1
            print(f"  [MISMATCH] OpenAlex: title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            skipped += 1
            print(f"  [SKIP] OpenAlex: HTTP {exc.code}")
        else:
            failed += 1
            print(f"  [ERROR] OpenAlex: HTTP {exc.code}")
    except Exception as exc:
        skipped += 1
        print(f"  [SKIP] OpenAlex: {type(exc).__name__}: {exc}")

    ok = confirmed >= 1 and failed == 0
    print(f"  confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: at least one provider confirms title+year, none contradict", ok)
    return ok


def load_record():
    here = Path(__file__).resolve()
    shard = here.parents[4] / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    print("== Catalog checks (from the shard record itself) ==")
    rec = load_record()
    if rec is None:
        check("record present in shard", False, f"({PROBLEM_ID} not found)")
        return False
    check("record present in shard", True)

    v = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", f"(got {v.get('tier')!r})")
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", f"(got {v.get('adapter')!r})")
    check(
        "verifier still pending",
        str(v.get("verifier_repo", "")).startswith("verifiers/pending/"),
        f"(got {v.get('verifier_repo')!r})",
    )
    criteria = v.get("criteria") or ""
    check(
        "criteria demand lab confirmation or expert review",
        "lab confirmation or expert review" in criteria,
        f"(criteria={criteria!r})",
    )
    statement = rec.get("statement") or ""
    check(
        "statement is boilerplate (no problem content)",
        statement.startswith("Peer-reviewed open frontier"),
        f"(statement={statement!r})",
    )
    check(
        "entry itself flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        f"(got {rec.get('spec_audit')!r})",
    )
    pinning_keys = {"hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
                    "sample_size", "assay", "control_group", "effect_size", "tolerance",
                    "stage_weighting", "baseline", "seed", "endpoint", "significance"}
    present = pinning_keys & set(v.keys())
    check("verification object has zero pinning keys", not present, f"(present: {sorted(present)})")

    haystack = (statement + " " + criteria).lower()
    missing = [t for t in ("hypothesis", "metric", "dataset", "threshold", "pass bar",
                           "protocol", "sample size", "assay", "control group",
                           "effect size", "tolerance", "weighting", "baseline", "seed")
               if t not in haystack]
    check(
        "statement+criteria name no pinning term",
        len(missing) == 14,
        f"(missing={missing})",
    )
    subject_terms = [t for t in ("open educational", "grand challenge 2020", "oer")
                     if t in haystack]
    check(
        "statement+criteria do not even name the paper's subject",
        not subject_terms,
        f"(found: {subject_terms})",
    )
    sources = rec.get("sources") or [{}]
    check(
        "source URL is the expected DOI",
        sources[0].get("url") == "https://doi.org/" + DOI,
        f"(got {sources[0].get('url')!r})",
    )
    check("publication_year is 2020", rec.get("publication_year") == EXPECTED_YEAR,
          f"(got {rec.get('publication_year')!r})")
    return True


def two_stage_verdict(stage1, stage2, bar1, bar2):
    return stage1 >= bar1 and stage2 >= bar2


def synthetic_fixtures():
    print("== SYNTHETIC exact-fraction fixtures (labeled synthetic; not source-paper data) ==")
    # Same submission, two plausible unstated pass-bar pairs -> opposite verdicts.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(s1, s2, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(s1, s2, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC: same scores fail strict bars (4/5, 3/4)", strict is False)
    check("SYNTHETIC: opposite verdicts for identical submission", lenient != strict)

    # Controls: high scores pass both bar pairs; zero scores fail both.
    check("SYNTHETIC control: (9/10, 9/10) passes both bar pairs",
          two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control: (0, 0) fails both bar pairs",
          not two_stage_verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage_verdict(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # The "lab confirmation OR expert review" disjunction is unresolved:
    # an expert-review-only submission passes the OR-reading and fails the
    # lab-required reading.
    def or_reading(screening, lab, expert):
        return screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))

    def lab_required_reading(screening, lab, expert):
        return screening >= Fraction(1, 2) and lab >= Fraction(1, 2)

    scr, lab, exp = Fraction(1), Fraction(0), Fraction(1)
    check("SYNTHETIC: expert-only submission (screening 1, lab 0, expert 1) passes OR-reading",
          or_reading(scr, lab, exp) is True)
    check("SYNTHETIC: same submission fails lab-required reading",
          lab_required_reading(scr, lab, exp) is False)

    # Unstated stage weighting flips rankings: X(9,1) vs Y(5,5).
    def weighted(x1, x2, w1, w2):
        return w1 * x1 + w2 * x2

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    x_a, y_a = weighted(*x, 9, 1), weighted(*y, 9, 1)
    x_b, y_b = weighted(*x, 1, 9), weighted(*y, 1, 9)
    check("SYNTHETIC: weighting (9,1) ranks X above Y (82 > 50)", x_a == 82 and y_a == 50 and x_a > y_a)
    check("SYNTHETIC: weighting (1,9) ranks X below Y (18 < 50)", x_b == 18 and y_b == 50 and x_b < y_b)
    check("SYNTHETIC: rank flip across unstated stage weightings", (x_a > y_a) != (x_b > y_b))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="run catalog checks + synthetic fixtures only (no network)")
    args = parser.parse_args()

    if args.offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        live_check()

    print(f"OVERALL: {'PASS' if checks_passed == checks_run else 'FAIL'} ({checks_passed}/{checks_run} checks)")
    return 0 if checks_passed == checks_run else 1


if __name__ == "__main__":
    sys.exit(main())
