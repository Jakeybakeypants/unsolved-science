#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20239.

Verifies (a) the catalog entry for SOC-20239 is graded tier3_hybrid_lab
with a pending verifier and no pinned claim/metric/dataset/pass bars,
(b) live source identity for DOI 10.1016/j.cpa.2022.102475 via Crossref
and OpenAlex (default mode), and (c) with labeled SYNTHETIC exact-fraction
fixtures that the literal criteria give opposite verdicts under unstated
bars. Python 3.12 standard library only.

Usage:
  python3.12 jakeybakeypants-audit-soc-20239.py            # live + offline checks
  python3.12 jakeybakeypants-audit-soc-20239.py --offline  # offline checks only
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20239"
DOI = "10.1016/j.cpa.2022.102475"
EXPECTED_TITLE = "The blind spots of interdisciplinarity in addressing grand challenges"
EXPECTED_YEAR = 2022
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "blind spot", "interdisciplinarity", "interdisciplinary",
    "grand challenge",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "social-sciences.json"
        if cand.is_file():
            return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record found", rec is not None):
        return
    check("record id", rec.get("id") == PROBLEM_ID, str(rec.get("id")))
    check("record title", rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    check("publication_year 2022", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("spec_audit flag community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    ver = rec.get("verification") or {}
    check("tier tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter protocol_peer_review", ver.get("adapter") == "protocol_peer_review",
          str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20239",
          str(ver.get("verifier_repo")))
    check("criteria exact", ver.get("criteria") == EXPECTED_CRITERIA, str(ver.get("criteria")))
    statement = rec.get("statement") or ""
    check("statement boilerplate", "Peer-reviewed open frontier (2022" in statement)
    check("verification zero pinning keys",
          set(ver.keys()) == {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"},
          f"keys={sorted(ver.keys())}")
    sources = rec.get("sources") or []
    check("source DOI url", bool(sources) and sources[0].get("url") == f"https://doi.org/{DOI}",
          str(sources[0].get("url") if sources else None))
    text = (statement + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")


def passes_both(scores, bars):
    return scores[0] >= bars[0] and scores[1] >= bars[1]


def synthetic_checks():
    print("SYNTHETIC exact-fraction fixtures (not measurements of the paper):")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    s = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC stage scores (7/10,3/5) pass lenient bars (1/2,1/2)",
          passes_both(s, lenient))
    check("SYNTHETIC stage scores (7/10,3/5) fail strict bars (4/5,3/4) [opposite verdict]",
          not passes_both(s, strict))
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          passes_both(hi, lenient) and passes_both(hi, strict))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not passes_both(lo, lenient) and not passes_both(lo, strict))
    # Expert-only submission: screening 1, lab 0, expert 1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    bar = Fraction(1, 2)
    or_reading = screening >= bar and (lab >= bar or expert >= bar)
    lab_required = screening >= bar and lab >= bar
    check("SYNTHETIC expert-only passes OR-reading, fails lab-required reading [disjunction flip]",
          or_reading and not lab_required)
    # Stage-weighting rank flip: X(9/10,1/10) vs Y(1/2,1/2).
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    def wavg(v, w):
        return (w[0] * v[0] + w[1] * v[1]) / (w[0] + w[1])
    w1, w2 = (9, 1), (1, 9)
    check("SYNTHETIC rank flip: X>Y under weighting (9,1), X<Y under (1,9)",
          wavg(x, w1) == Fraction(41, 50) and wavg(y, w1) == Fraction(1, 2)
          and wavg(x, w1) > wavg(y, w1)
          and wavg(x, w2) == Fraction(9, 50) and wavg(x, w2) < wavg(y, w2),
          f"X(9,1)={wavg(x, w1)} Y={wavg(y, w1)} X(1,9)={wavg(x, w2)}")


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Muse-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0
    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        status, data = fetch_json(url)
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0]:
                years.append(dp[0][0])
        # Catalog/OpenAlex year is 2022 (online/created); Crossref issue year is 2023.
        year_ok = EXPECTED_YEAR in years or any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        ok = title == EXPECTED_TITLE and year_ok
        note = f"title={title!r} years={years} (2023 issue vs 2022 catalog/online noted)"
        if check("Crossref live identity", ok, note):
            confirmed += 1
            print("Crossref: CONFIRMED")
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"Crossref: SKIP (HTTP {e.code})")
        else:
            failed += 1
            check("Crossref live identity", False, f"HTTP {e.code}")
    except Exception as e:  # network error -> SKIP per spec
        skipped += 1
        print(f"Crossref: SKIP ({e!r})")
    # OpenAlex
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        status, data = fetch_json(url)
        title = data.get("title") or ""
        year = data.get("publication_year")
        ok = title == EXPECTED_TITLE and year == EXPECTED_YEAR
        if check("OpenAlex live identity", ok, f"title={title!r} year={year} id={data.get('id')}"):
            confirmed += 1
            print("OpenAlex: CONFIRMED")
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"OpenAlex: SKIP (HTTP {e.code})")
        else:
            failed += 1
            check("OpenAlex live identity", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"OpenAlex: SKIP ({e!r})")
    print(f"live: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one live provider confirms", confirmed >= 1 and failed == 0)


def main():
    offline = "--offline" in sys.argv[1:]
    catalog_checks()
    synthetic_checks()
    if not offline:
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
