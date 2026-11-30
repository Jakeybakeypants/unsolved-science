#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20247 (Unsolved Science).

Catalog entry SOC-20247 — "Metaorganizing Collaborative Innovation for
Action on Grand Challenges" (2022, DOI 10.1109/tem.2021.3135792) — is
graded tier3_hybrid_lab / protocol_peer_review with criteria
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review." and a
pending verifier (verifiers/pending/soc-20247).

This artifact demonstrates the concrete acceptance-criteria failure:
the catalog statement is boilerplate and, together with the criteria,
pins no hypothesis/claim, metric, dataset, pass bar, protocol, or
stage weighting, so the literal criteria admit opposite verdicts for
the same submission under different unstated readings.  All numeric
fixtures below are SYNTHETIC and labeled as such; they make no claim
about the source paper's subject matter.

Modes:
  live (default): verify the source identity (DOI title + year) via
                  Crossref and OpenAlex; require >=1 provider to
                  confirm; HTTP 429/404 count as SKIP. Also runs the
                  offline catalog checks.
  --offline:      catalog checks + labeled SYNTHETIC exact-fraction
                  fixtures only (no network).

Prints "OVERALL: PASS" and exits 0 on success; exits 1 otherwise.
Python 3.12 standard library only.
"""

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request
from fractions import Fraction

PROBLEM_ID = "SOC-20247"
EXPECTED_TITLE = "Metaorganizing Collaborative Innovation for Action on Grand Challenges"
EXPECTED_YEAR = 2022
DOI = "10.1109/tem.2021.3135792"
SHARD = "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population", "accuracy", "error rate", "refutation",
]
SUBJECT_TERMS = [
    "metaorganiz", "collaborative innovation", "grand challenge",
    "innovation", "collaboration",
]

FAILURES = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)
    return ok


def load_record():
    root = pathlib.Path(__file__).resolve().parents[4]
    data = json.loads((root / SHARD).read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if rec is None:
        check("catalog record present", False, f"{PROBLEM_ID} not found in {SHARD}")
        return
    v = rec.get("verification") or {}
    check("catalog record present", True, rec.get("title", ""))
    check("status open", rec.get("status") == "open", str(rec.get("status")))
    check("tier is tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab", str(v.get("tier")))
    check("adapter is protocol_peer_review", v.get("adapter") == "protocol_peer_review", str(v.get("adapter")))
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/soc-20247", str(v.get("verifier_repo")))
    check("spec_audit flagged", rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("criteria mention two-stage lab validation",
          "lab confirmation" in (v.get("criteria") or "").lower(), v.get("criteria", "")[:80])
    pinning_keys = {"hypothesis", "metric", "dataset", "pass_bar", "threshold",
                    "protocol", "stage_weighting", "baseline", "seed"}
    present_keys = pinning_keys & set(v.keys())
    check("verification object has zero pinning keys", not present_keys,
          f"keys={sorted(v.keys())}")
    text = (rec.get("statement", "") + " " + v.get("criteria", "")).lower()
    pin = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", not pin, f"present={pin}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", not subj, f"present={subj}")
    srcs = rec.get("sources") or []
    check("source DOI matches", any(DOI in (s.get("url") or "") for s in srcs),
          str([s.get("url") for s in srcs]))
    check("publication year 2022", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures (no claim about the paper)."""
    print("-- SYNTHETIC fixtures (exact fractions; labeled synthetic) --")

    def verdict(s1, s2, b1, b2):
        return s1 >= b1 and s2 >= b2

    # Opposite verdicts under unstated pass bars.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = verdict(s1, s2, Fraction(1, 2), Fraction(1, 2))
    strict = verdict(s1, s2, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10,3/5) pass lenient bars, fail strict bars",
          lenient and not strict, f"lenient={lenient} strict={strict}")

    # Controls: extremes agree under both bar sets.
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          verdict(*hi, Fraction(1, 2), Fraction(1, 2)) and verdict(*hi, Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not verdict(*lo, Fraction(1, 2), Fraction(1, 2)) and not verdict(*lo, Fraction(4, 5), Fraction(3, 4)))

    # Lab-vs-expert-review disjunction: expert-only submission flips.
    screen, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screen >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes OR-reading, fails lab-required reading",
          or_reading and not lab_required, f"or={or_reading} lab_required={lab_required}")

    # Stage-weighting rank flip.
    def weighted(s1, s2, w1, w2):
        return (w1 * s1 + w2 * s2) / (w1 + w2)

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    a = weighted(*x, 9, 1) > weighted(*y, 9, 1)   # 41/50 > 1/2
    b = weighted(*x, 1, 9) < weighted(*y, 1, 9)   # 9/50 < 1/2
    check("SYNTHETIC stage-weighting rank flip (9,1) vs (1,9)",
          a and b, f"X/Y under (9,1)={weighted(*x,9,1)} vs {weighted(*y,9,1)}; under (1,9)={weighted(*x,1,9)} vs {weighted(*y,1,9)}")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join((t or "").lower().split()).rstrip(".")


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        if norm_title(title) == norm_title(EXPECTED_TITLE) and EXPECTED_YEAR in years:
            print(f"[PASS] Crossref confirms DOI title+year — years={years}")
            confirmed += 1
        else:
            print(f"[FAIL] Crossref mismatch — title={title!r} years={years}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] Crossref HTTP {e.code}")
            skipped += 1
        else:
            print(f"[FAIL] Crossref HTTP {e.code}")
            failed += 1
    except Exception as e:  # network errors count as SKIP
        print(f"[SKIP] Crossref error: {e}")
        skipped += 1

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        wid = (data.get("id") or "").rsplit("/", 1)[-1]
        if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
            print(f"[PASS] OpenAlex confirms DOI title+year — {wid} year={year}")
            confirmed += 1
        else:
            print(f"[FAIL] OpenAlex mismatch — title={title!r} year={year} id={wid}")
            failed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            print(f"[SKIP] OpenAlex HTTP {e.code}")
            skipped += 1
        else:
            print(f"[FAIL] OpenAlex HTTP {e.code}")
            failed += 1
    except Exception as e:
        print(f"[SKIP] OpenAlex error: {e}")
        skipped += 1

    check("at least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("no provider contradicts source identity", failed == 0,
          f"failed={failed}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()

    catalog_checks()
    synthetic_fixtures()
    if not args.offline:
        live_checks()

    total = "offline" if args.offline else "live+offline"
    if FAILURES:
        print(f"OVERALL: FAIL ({total}) — {FAILURES}")
        return 1
    print(f"OVERALL: PASS ({total})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
