#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20183 (Unsolved Science).

Entry under audit: SOC-20183 - "Using System Dynamics for Grand Challenges:
The ESDMA Approach" (2013, DOI 10.1002/sres.2225), graded tier3_hybrid_lab /
protocol_peer_review with a pending verifier.

Two modes:
  live (default): verify the source identity (exact title + year 2013) via
      Crossref and OpenAlex. At least one provider must confirm; HTTP
      429/404 or a print-vs-online year off-by-one counts as SKIP, not
      failure, provided another provider confirms.
  --offline: catalog checks against web/data/shards/social-sciences.json
      plus labeled SYNTHETIC exact-fraction fixtures proving that the
      literal tier3 criteria yield opposite verdicts under unstated bars,
      an unresolved lab-vs-expert-review disjunction, and unstated stage
      weightings. The fixtures are synthetic; they demonstrate that the
      criteria are under-specified, not that any real submission exists.

Prints "OVERALL: PASS" and exits 0 on success. Python 3.12 stdlib only.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20183"
EXPECTED_TITLE = "Using System Dynamics for Grand Challenges: The ESDMA Approach"
EXPECTED_YEAR = 2013
DOI = "10.1002/sres.2225"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "effect size", "tolerance", "stage weighting",
    "baseline", "seed", "endpoint", "significance", "intervention",
    "outcome measure", "measurement", "assay", "control group",
    "randomized", "randomised",
]
PINNING_KEYS = {
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass_bar",
    "protocol", "sample_size", "effect_size", "tolerance", "stage_weighting",
    "baseline", "seed", "endpoint", "significance", "intervention",
    "outcome_measure",
}

results = []


def check(name, ok, detail=""):
    results.append(ok)
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def http_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "jakeybakeypants-audit-soc-20183/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = http_json(url).get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("issued", "published", "published-online", "published-print"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        title_ok = bool(titles) and titles[0].strip().lower() == EXPECTED_TITLE.lower()
        if title_ok and EXPECTED_YEAR in years:
            confirmed += 1
            print(f"[CONFIRMED] Crossref exact title, years={years}")
        elif title_ok:
            skipped += 1
            print(f"[SKIP] Crossref exact title but years={years} "
                  f"(print-vs-online year discrepancy vs catalog {EXPECTED_YEAR})")
        else:
            failed += 1
            print(f"[FAILED] Crossref title mismatch: {titles!r}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] Crossref HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    url = "https://api.openalex.org/works/doi:" + urllib.parse.quote(DOI, safe="/")
    try:
        work = http_json(url)
        title = (work.get("title") or "").strip()
        year = work.get("publication_year")
        wid = work.get("id", "")
        if title.lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex ({wid}) exact title, year {year}")
        elif title.lower() == EXPECTED_TITLE.lower():
            skipped += 1
            print(f"[SKIP] OpenAlex ({wid}) exact title but year {year} "
                  f"(vs catalog {EXPECTED_YEAR})")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex title mismatch: {title!r}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    ok = confirmed >= 1 and failed == 0
    print(f"live: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live source check (>=1 provider confirms title+year)", ok)


def offline_checks():
    repo_root = Path(__file__).resolve().parents[4]
    shard_path = repo_root / "web/data/shards/social-sciences.json"
    data = json.loads(shard_path.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    record = next((it for it in items if it.get("id") == PROBLEM_ID), None)

    check("catalog record exists", record is not None)
    if record is None:
        return
    check("title matches", record.get("title") == EXPECTED_TITLE, record.get("title", ""))
    check("publication_year == 2013", record.get("publication_year") == EXPECTED_YEAR,
          str(record.get("publication_year")))
    check("status open", record.get("status") == "open", record.get("status", ""))
    check("spec_audit flag community_audit_needed",
          record.get("spec_audit") == "community_audit_needed",
          record.get("spec_audit", ""))
    src_url = (record.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src_url == f"https://doi.org/{DOI}", src_url)

    ver = record.get("verification") or {}
    check("tier == tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", ver.get("tier", ""))
    check("adapter == protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", ver.get("adapter", ""))
    check("verifier pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20183",
          ver.get("verifier_repo", ""))
    check("criteria text as expected", ver.get("criteria") == EXPECTED_CRITERIA,
          ver.get("criteria", ""))

    pinning_keys = sorted(set(ver) & PINNING_KEYS)
    check("verification object has zero pinning keys", not pinning_keys,
          f"keys={sorted(ver)} pinning={pinning_keys}")

    text = (record.get("statement", "") + " " + ver.get("criteria", "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning terms", not present, f"present={present}")

    # --- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---
    print("--- SYNTHETIC fixtures (synthetic, exact fractions) ---")

    def passes_two_stage(stage1, stage2, bar1, bar2):
        return stage1 >= bar1 and stage2 >= bar2

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          passes_two_stage(s1, s2, *lenient))
    check("SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          not passes_two_stage(s1, s2, *strict))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          passes_two_stage(Fraction(9, 10), Fraction(9, 10), *lenient)
          and passes_two_stage(Fraction(9, 10), Fraction(9, 10), *strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not passes_two_stage(Fraction(0), Fraction(0), *lenient)
          and not passes_two_stage(Fraction(0), Fraction(0), *strict))

    # Disjunction: "experimental lab confirmation or expert review"
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening == 1 and (lab == 1 or expert == 1)
    lab_required = screening == 1 and lab == 1
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading",
          not lab_required)

    # Stage-weighting rank flip
    def weighted(x, y, w):
        return w[0] * x + w[1] * y

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    xw1, yw1 = weighted(*x, (9, 1)), weighted(*y, (9, 1))
    xw2, yw2 = weighted(*x, (1, 9)), weighted(*y, (1, 9))
    check("SYNTHETIC rank flip under weighting (9,1): X=82 > Y=50",
          xw1 == 82 and yw1 == 50 and xw1 > yw1)
    check("SYNTHETIC rank flip under weighting (1,9): X=18 < Y=50",
          xw2 == 18 and yw2 == 50 and xw2 < yw2)


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    total = len(results)
    passed = sum(results)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
