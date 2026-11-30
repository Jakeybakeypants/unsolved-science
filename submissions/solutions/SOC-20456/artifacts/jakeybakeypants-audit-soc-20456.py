#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20456 (Unsolved Science).

Problem: SOC-20456 - "Shaping the Agenda of a Grand Challenge: Institutional
Mediation of Priorities in Avian Influenza Research" (2015,
DOI 10.2139/ssrn.2699844).

Audit finding (verified from the catalog record itself): the entry is graded
tier3_hybrid_lab / protocol_peer_review with criteria "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review", but the statement is boilerplate, the verifier
is still pending (verifiers/pending/soc-20456), and statement+criteria name no
hypothesis, metric, dataset, threshold, pass bar, protocol, sample size, assay,
control group, effect size, tolerance, stage weighting, baseline, or seed.
The offline fixtures below are SYNTHETIC (labeled as such) and prove with exact
fractions that the same submission receives opposite verdicts under different
unstated bars, so the acceptance criteria as written cannot decide acceptance.

Modes:
  (default)  live source check: verify DOI title+year via Crossref and
             OpenAlex (require >=1 provider to confirm; HTTP 429/404 = SKIP).
  --offline  catalog-record checks + SYNTHETIC exact-fraction fixtures.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on success.
"""

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.2139/ssrn.2699844"
EXPECTED_TITLE = (
    "Shaping the Agenda of a Grand Challenge: Institutional Mediation of "
    "Priorities in Avian Influenza Research"
)
EXPECTED_YEAR = 2015
PROBLEM_ID = "SOC-20456"

PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "weighting", "baseline", "seed", "endpoint",
    "significance", "measurement", "endpoint", "replication",
]
# Subject terms of the source paper; the boilerplate statement names none.
SUBJECT_TERMS = ["influenza", "avian", "institutional", "agenda", "grand challenge"]

results = []


def record(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" - {detail}" if detail else ""))


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                "User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0
    # --- Crossref ---
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = fetch_json(url).get("message", {})
        titles = msg.get("title") or []
        years = set()
        for key in ("published", "published-online", "published-print", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.add(int(parts[0]))
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"Crossref: CONFIRMED title match, years={sorted(years)}")
        else:
            failed += 1
            print(f"Crossref: FAILED title_ok={title_ok} years={sorted(years)} titles={titles}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"Crossref: FAILED (HTTP {e.code})")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")

    # --- OpenAlex ---
    url = "https://api.openalex.org/works/doi:" + DOI
    try:
        work = fetch_json(url)
        title_ok = norm_title(work.get("title") or work.get("display_name")) == norm_title(EXPECTED_TITLE)
        year = work.get("publication_year")
        year_ok = year is not None and abs(int(year) - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"OpenAlex: CONFIRMED id={work.get('id')} year={year} "
                  f"cited_by={work.get('cited_by_count')}")
        else:
            failed += 1
            print(f"OpenAlex: FAILED title_ok={title_ok} year={year} title={work.get('title')}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            print(f"OpenAlex: FAILED (HTTP {e.code})")
    except Exception as e:
        skipped += 1
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")

    ok = confirmed >= 1 and failed == 0
    record("live source check (>=1 provider confirms DOI title+year)", ok,
           f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return ok


def load_record():
    # submissions/solutions/SOC-20456/artifacts/<this file> -> repo root is 4 up.
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_check():
    rec = load_record()
    record("catalog record found", rec is not None)
    if rec is None:
        return False
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    record("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    record("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    record("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/soc-20456",
           str(ver.get("verifier_repo")))
    record("criteria is the generic two-stage text",
           criteria.startswith("Two-stage validation:"))
    record("criteria leaves lab-vs-expert-review disjunction unresolved",
           "experimental lab confirmation or expert review" in criteria)
    record("statement is boilerplate (no problem-specific claim)",
           statement.startswith("Peer-reviewed open frontier"))
    record("verification object has zero pinning keys",
           set(ver.keys()) <= {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
           f"keys={sorted(ver.keys())}")
    present = [t for t in PINNING_TERMS if t in text]
    record("statement+criteria name no pinning term", not present, f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    record("statement+criteria name no subject term of the paper", not subj, f"present={subj}")
    record("entry itself flags spec_audit: community_audit_needed",
           rec.get("spec_audit") == "community_audit_needed")
    record("status is open", rec.get("status") == "open")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    record("source URL is the DOI", src == "https://doi.org/" + DOI, src)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic; not real data) ---
    print("SYNTHETIC fixtures (exact fractions; illustrative only, no real submission data):")

    def verdict(stage1, stage2, bar1, bar2):
        return stage1 >= bar1 and stage2 >= bar2

    # Same submission, opposite verdicts under lenient vs strict unstated bars.
    s = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    record("SYNTHETIC: scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
           verdict(*s, *lenient) is True)
    record("SYNTHETIC: same scores fail strict bars (4/5, 3/4) -> opposite verdict",
           verdict(*s, *strict) is False)
    # Controls: extremes agree under both readings.
    record("SYNTHETIC control: (9/10, 9/10) passes both bar sets",
           verdict(Fraction(9, 10), Fraction(9, 10), *lenient) and
           verdict(Fraction(9, 10), Fraction(9, 10), *strict))
    record("SYNTHETIC control: (0, 0) fails both bar sets",
           not verdict(Fraction(0), Fraction(0), *lenient) and
           not verdict(Fraction(0), Fraction(0), *strict))

    # Expert-only submission flips on the unresolved "lab OR expert review" disjunction.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    record("SYNTHETIC: expert-only submission passes OR-reading of criteria", or_reading is True)
    record("SYNTHETIC: same submission fails lab-required reading -> opposite verdict",
           lab_required is False)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5) under weights (9,1) vs (1,9).
    def weighted(a, b, wa, wb):
        return wa * a + wb * b
    x1, y1 = weighted(9, 1, 9, 1), weighted(5, 5, 9, 1)
    x2, y2 = weighted(9, 1, 1, 9), weighted(5, 5, 1, 9)
    record("SYNTHETIC: weighting (9,1) ranks X(9,1) above Y(5,5): 82 > 50", x1 > y1)
    record("SYNTHETIC: weighting (1,9) ranks X below Y: 18 < 50 -> rank flip", x2 < y2)

    return all(ok for _, ok in results)


def main(argv):
    if "--offline" in argv:
        ok = offline_check()
    else:
        ok = live_check()
    passed = sum(1 for _, o in results if o)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(results)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
