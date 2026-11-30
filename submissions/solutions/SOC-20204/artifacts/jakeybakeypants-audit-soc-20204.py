#!/usr/bin/env python3.12
"""Spec-audit artifact for Unsolved Science entry SOC-20204.

Entry: "Designing a deep-tech venture builder to address grand challenges
and overcome the valley of death" (2023, DOI 10.1007/s41469-023-00144-y).

The catalog grades this entry tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review.",
but the entry pins no hypothesis, metric, dataset, threshold, pass bar,
protocol, or stage weighting, and its verifier is still pending
(verifiers/pending/soc-20204).

Modes:
  live (default): verify the source identity via Crossref and OpenAlex
    (require >=1 provider to confirm title+year; HTTP 429/404 -> SKIP).
  --offline: run catalog checks plus labeled SYNTHETIC exact-fraction
    fixtures proving opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s41469-023-00144-y"
EXPECTED_TITLE = (
    "Designing a deep-tech venture builder to address grand challenges "
    "and overcome the valley of death"
)
EXPECTED_YEAR = 2023
PROBLEM_ID = "SOC-20204"
SHARD_REL = "web/data/shards/social-sciences.json"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return bool(ok)


def norm_title(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:noreply@example.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0

    # --- Crossref ---
    cr_url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(cr_url)
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        years = []
        for key in ("published", "issued", "published-print", "published-online"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("Crossref title+year", True, f"title match, years={years} CONFIRMED")
        else:
            failed += 1
            check(
                "Crossref title+year",
                False,
                f"title_ok={title_ok} years={years}",
            )
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            check("Crossref title+year", True, f"HTTP {e.code} -> SKIP")
        else:
            failed += 1
            check("Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.
        skipped += 1
        check("Crossref title+year", True, f"{type(e).__name__} -> SKIP")

    # --- OpenAlex ---
    oa_url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        data = fetch_json(oa_url)
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        wid = data.get("id", "")
        title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            check("OpenAlex title+year", True, f"{wid} year={year} CONFIRMED")
        else:
            failed += 1
            check(
                "OpenAlex title+year",
                False,
                f"title_ok={title_ok} year={year}",
            )
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            check("OpenAlex title+year", True, f"HTTP {e.code} -> SKIP")
        else:
            failed += 1
            check("OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        check("OpenAlex title+year", True, f"{type(e).__name__} -> SKIP")

    check(
        ">=1 provider confirms source identity",
        confirmed >= 1,
        f"confirmed={confirmed} skipped={skipped} failed={failed}",
    )
    check("no provider contradicts source identity", failed == 0, f"failed={failed}")
    return confirmed, skipped, failed


def find_record():
    here = Path(__file__).resolve()
    # artifact lives at submissions/solutions/SOC-20204/artifacts/<this file>
    root = here.parents[4]
    shard = root / SHARD_REL
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    check("catalog record found", rec is not None, PROBLEM_ID)
    if rec is None:
        return
    check("record title matches", norm_title(rec.get("title")) == norm_title(EXPECTED_TITLE))
    check("record year matches", rec.get("publication_year") == EXPECTED_YEAR)
    check("record status open", rec.get("status") == "open")
    check(
        "record flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check(
        "verifier still pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20204",
        str(ver.get("verifier_repo")),
    )
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
        f"keys={sorted(ver.keys())}",
    )
    stmt = (rec.get("statement") or "").lower()
    crit = (ver.get("criteria") or "").lower()
    check("statement is boilerplate frontier text", "peer-reviewed open frontier" in stmt)
    check(
        "criteria is the generic two-stage text",
        "two-stage validation" in crit and "experimental lab confirmation or expert review" in crit,
    )
    text = stmt + " " + crit
    pinning_terms = [
        "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group", "effect size",
        "tolerance", "stage weighting", "weighting", "baseline", "seed",
        "endpoint", "significance", "intervention", "outcome measure",
        "measurement", "population",
    ]
    subject_terms = ["deep-tech", "venture builder", "valley of death", "grand challenges"]
    present = [t for t in pinning_terms + subject_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(
        "statement+criteria name no pinning or subject terms",
        present == [],
        f"present={present}",
    )
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("record source is the DOI", src == f"https://doi.org/{DOI}", src)


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures: opposite verdicts under
    unstated bars. These demonstrate underspecification of the catalog
    entry's acceptance criteria only; they say nothing about the source
    paper's subject matter."""
    print("SYNTHETIC fixtures (labeled synthetic; exact fractions):")

    def two_stage(s1, s2, b1, b2):
        return s1 >= b1 and s2 >= b2

    # Same submission, lenient vs strict unstated bars -> opposite verdicts.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(s1, s2, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(s1, s2, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores pass lenient bars", lenient is True, "7/10,3/5 vs 1/2,1/2")
    check("SYNTHETIC same scores fail strict bars", strict is False, "7/10,3/5 vs 4/5,3/4")
    check("SYNTHETIC opposite verdicts under unstated bars", lenient != strict)

    # Controls: strong scores pass both, zero scores fail both.
    check(
        "SYNTHETIC control strong scores pass both bar sets",
        two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
        and two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)),
    )
    check(
        "SYNTHETIC control zero scores fail both bar sets",
        not two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
        and not two_stage(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)),
    )

    # Disjunction flip: expert-only submission passes the OR-reading of
    # "lab confirmation or expert review" and fails the lab-required reading.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only passes OR-reading", or_reading is True)
    check("SYNTHETIC expert-only fails lab-required reading", lab_required is False)
    check("SYNTHETIC disjunction flip", or_reading != lab_required)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5) swap rank across weightings.
    def weighted(x, y, w1, w2):
        return w1 * x + w2 * y

    x1, x2 = Fraction(9, 10), Fraction(1, 10)
    y1, y2 = Fraction(1, 2), Fraction(1, 2)
    w_screen = (weighted(x1, x2, 9, 1), weighted(y1, y2, 9, 1))  # 82/10 vs 50/10
    w_lab = (weighted(x1, x2, 1, 9), weighted(y1, y2, 1, 9))     # 18/10 vs 50/10
    check(
        "SYNTHETIC X beats Y under screening-heavy weighting",
        w_screen[0] > w_screen[1],
        f"{w_screen[0]} > {w_screen[1]}",
    )
    check(
        "SYNTHETIC Y beats X under lab-heavy weighting",
        w_lab[0] < w_lab[1],
        f"{w_lab[0]} < {w_lab[1]}",
    )
    check("SYNTHETIC stage-weighting rank flip", (w_screen[0] > w_screen[1]) != (w_lab[0] > w_lab[1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip live provider checks")
    args = ap.parse_args()

    if not args.offline:
        live_checks()

    rec = find_record()
    catalog_checks(rec)
    synthetic_fixtures()

    total = len(CHECKS)
    passed = sum(1 for _, ok, _ in CHECKS if ok)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
