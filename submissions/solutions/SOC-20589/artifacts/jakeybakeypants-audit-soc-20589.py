#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20589.

SOC-20589: "The economic value of patented inventions: Thoughts and some
open questions" (2013, DOI 10.1016/j.ijindorg.2013.02.007).

Catalog record grades this entry tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review.", verifier
verifiers/pending/soc-20589, and a boilerplate statement naming no hypothesis,
metric, dataset, threshold, pass bar, or protocol.

Live mode: verify source identity (title + year) via Crossref and OpenAlex
for DOI 10.1016/j.ijindorg.2013.02.007. Require >=1 provider to confirm;
treat HTTP 429/404 as SKIP. Print-vs-online year off-by-one tolerated with
a note.

Offline mode (--offline): catalog checks + labeled SYNTHETIC exact-fraction
fixtures proving opposite verdicts under unstated bars:
- stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2), fail strict (4/5, 3/4)
- controls (9/10, 9/10) pass both; (0, 0) fails both
- expert-only submission (screening 1, lab 0, expert 1) passes the
  "or expert review" OR-reading, fails the lab-required reading
- X(9/10,1/10)/Y(1/2,1/2) rank flip 41/50>1/2 vs 9/50<1/2 across stage
  weightings (9,1) vs (1,9)

Python 3.12 standard library only.
"""
import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.1016/j.ijindorg.2013.02.007"
EXPECTED_TITLE = "The economic value of patented inventions: Thoughts and some open questions"
EXPECTED_YEAR = 2013
CATALOG_ID = "SOC-20589"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "economic value", "patented invention", "patent", "invention",
    "intellectual property", "valuation", "open question",
]
PINNING_KEYS = {
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass_bar",
    "pass_bars", "protocol", "sample_size", "assay", "control_group",
    "effect_size", "tolerance", "stage_weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome_measure",
    "measurement", "population", "accuracy", "error_rate", "refutation",
    "statement", "target", "bound",
}

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))


def load_catalog_record():
    root = pathlib.Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == CATALOG_ID:
            return it
    return None


def catalog_checks():
    rec = load_catalog_record()
    check("catalog record present", rec is not None)
    if rec is None:
        return
    check("title matches expected", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("publication_year == 2013", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("spec_audit flag community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is DOI", src == f"https://doi.org/{DOI}", src)
    v = rec.get("verification") or {}
    check("tier tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter protocol_peer_review", v.get("adapter") == "protocol_peer_review",
          str(v.get("adapter")))
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/soc-20589",
          str(v.get("verifier_repo")))
    check("verification object has zero pinning keys",
          not (set(v.keys()) & PINNING_KEYS), f"keys={sorted(v.keys())}")
    text = ((rec.get("statement") or "") + " " + (v.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    check("criteria mention two-stage lab/expert disjunction",
          "lab confirmation or expert review" in (v.get("criteria") or "").lower())


def synthetic_fixtures():
    # SYNTHETIC fixtures (labeled synthetic; exact fractions; not paper data).
    print("SYNTHETIC fixtures (exact fractions; not derived from the source paper):")

    def verdict(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores pass lenient bars", verdict(scores, lenient),
          f"scores={scores} bars={lenient}")
    check("SYNTHETIC stage scores fail strict bars", not verdict(scores, strict),
          f"scores={scores} bars={strict}")
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          verdict((Fraction(9, 10), Fraction(9, 10)), lenient)
          and verdict((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not verdict((Fraction(0), Fraction(0)), lenient)
          and not verdict((Fraction(0), Fraction(0)), strict))

    def or_reading(screen, lab, expert, bar):
        return screen >= bar and (lab >= bar or expert >= bar)

    def lab_required(screen, lab, expert, bar):
        return screen >= bar and lab >= bar

    bar = Fraction(1, 2)
    check("SYNTHETIC expert-only passes OR-reading",
          or_reading(Fraction(1), Fraction(0), Fraction(1), bar))
    check("SYNTHETIC expert-only fails lab-required reading",
          not lab_required(Fraction(1), Fraction(0), Fraction(1), bar))

    def weighted(x, w):
        return (w[0] * x[0] + w[1] * x[1]) / (w[0] + w[1])

    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))
    w1, w2 = (9, 1), (1, 9)
    check("SYNTHETIC rank flip under stage weighting (9,1): X>Y",
          weighted(X, w1) > weighted(Y, w1),
          f"X={weighted(X, w1)} Y={weighted(Y, w1)}")
    check("SYNTHETIC rank flip under stage weighting (1,9): X<Y",
          weighted(X, w2) < weighted(Y, w2),
          f"X={weighted(X, w2)} Y={weighted(Y, w2)}")


def http_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science-audit/1.0 (mailto:noreply@example.com)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join((t or "").lower().replace("’", "'").split())


def crossref_check():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = http_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            return "SKIP", f"Crossref HTTP {e.code}"
        return "FAIL", f"Crossref HTTP {e.code}"
    except Exception as e:  # network etc.
        return "SKIP", f"Crossref error: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published-print", "published-online", "issued", "created", "deposited"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    note = ""
    if years and EXPECTED_YEAR not in years:
        note = f" (print-vs-online year note: years={years})"
    if title_ok and year_ok:
        return "CONFIRMED", f"Crossref exact title match, years {years}{note}"
    return "FAIL", f"Crossref title={title!r} years={years}"


def openalex_check():
    url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        data = http_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            return "SKIP", f"OpenAlex HTTP {e.code}"
        return "FAIL", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex error: {e}"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    wid = data.get("id", "")
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
    if title_ok and year_ok:
        return "CONFIRMED", f"OpenAlex exact title match, year {year}, id {wid}"
    return "FAIL", f"OpenAlex title={title!r} year={year}"


def live_checks():
    confirmed = skipped = failed = 0
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        status, detail = fn()
        print(f"{status}: {detail}")
        if status == "CONFIRMED":
            confirmed += 1
            check(f"{name} confirms source identity", True, detail)
        elif status == "SKIP":
            skipped += 1
        else:
            failed += 1
            check(f"{name} confirms source identity", False, detail)
    check(">=1 provider confirms source identity", confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures only")
    args = ap.parse_args()
    if args.offline:
        catalog_checks()
        synthetic_fixtures()
    else:
        catalog_checks()
        synthetic_fixtures()
        live_checks()
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
