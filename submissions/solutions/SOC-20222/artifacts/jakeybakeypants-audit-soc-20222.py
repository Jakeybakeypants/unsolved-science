#!/usr/bin/env python3
"""Spec audit artifact for SOC-20222.

Live mode: verifies DOI 10.1111/ijmr.12335 identity (title + year) via
Crossref and OpenAlex. Requires >=1 provider to confirm; HTTP 429/404
(or other provider errors) count as SKIP.

--offline mode: checks the catalog record for SOC-20222 and proves with
labeled SYNTHETIC exact-fraction fixtures that the tier3 two-stage
criteria, as written, give opposite verdicts on identical work.

Python 3.12 standard library only.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1111/ijmr.12335"
EXPECTED_TITLE = "Using review articles to address societal grand challenges"
EXPECTED_YEAR = 2023
PROBLEM_ID = "SOC-20222"

PASS = 0
FAIL = 0


def check(name, ok, detail=""):
    global PASS, FAIL
    if ok:
        PASS += 1
        print(f"PASS: {name}" + (f" ({detail})" if detail else ""))
    else:
        FAIL += 1
        print(f"FAIL: {name}" + (f" ({detail})" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live():
    confirmed = 0
    skipped = 0
    failed = 0

    # Crossref
    try:
        data = fetch_json("https://api.crossref.org/works/10.1111%2Fijmr.12335")
        msg = data.get("message", {})
        titles = msg.get("title", [])
        title = titles[0] if titles else ""
        years = []
        for key in ("published", "published-online", "published-print", "created"):
            parts = (msg.get(key, {}) or {}).get("date-parts", [])
            if parts and parts[0]:
                years.append(parts[0][0])
        title_ok = title.strip().lower() == EXPECTED_TITLE.lower()
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"CONFIRMED: Crossref title match, years={years}")
        else:
            failed += 1
            print(f"FAILED: Crossref title={title!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP: Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"FAILED: Crossref HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        skipped += 1
        print(f"SKIP: Crossref error {e}")

    # OpenAlex
    try:
        data = fetch_json("https://api.openalex.org/works/https://doi.org/10.1111/ijmr.12335")
        title = data.get("title", "") or data.get("display_name", "")
        year = data.get("publication_year")
        wid = data.get("id", "")
        title_ok = title.strip().lower() == EXPECTED_TITLE.lower()
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"CONFIRMED: OpenAlex {wid} title match, year={year}")
        else:
            failed += 1
            print(f"FAILED: OpenAlex title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"SKIP: OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"FAILED: OpenAlex HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        skipped += 1
        print(f"SKIP: OpenAlex error {e}")

    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms source identity", confirmed >= 1)
    check("no provider contradicts source identity", failed == 0)


def catalog_record():
    root = Path(__file__).resolve()
    # walk up to repo root (contains web/data/shards)
    for parent in root.parents:
        shard = parent / "web" / "data" / "shards" / "social-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
            return None
    return None


def offline():
    rec = catalog_record()
    check("catalog record found", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20222", str(ver.get("verifier_repo")))
    check("entry flags community_audit_needed", rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    check("verification object has zero pinning keys",
          set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
          f"keys={sorted(ver.keys())}")
    criteria = ver.get("criteria", "")
    check("criteria mention two-stage validation", "Two-stage validation" in criteria)
    text = (rec.get("statement", "") + " " + criteria).lower()
    pinning_terms = [
        "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group", "effect size",
        "tolerance", "stage weighting", "baseline", "seed", "endpoint",
        "significance", "intervention", "outcome measure", "measurement",
        "population",
    ]
    present = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning terms", present == [], f"present={present}")
    subject_terms = ["review article", "grand challenge", "societal"]
    present_subject = [t for t in subject_terms if t in text]
    check("statement+criteria name no subject terms", present_subject == [], f"present={present_subject}")

    # ---- SYNTHETIC fixtures (exact fractions; NOT data from the paper) ----
    def two_stage(stage1, stage2, bar1, bar2):
        return stage1 >= bar1 and stage2 >= bar2

    # Same stage scores, opposite verdicts under unstated bars.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(s1, s2, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(s1, s2, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC scores pass lenient bars", lenient is True)
    check("SYNTHETIC scores fail strict bars", strict is False)
    check("SYNTHETIC opposite verdicts on identical scores", lenient != strict)
    # Controls.
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Expert-only submission: passes OR-reading, fails lab-required reading.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening == 1 and (lab == 1 or expert == 1)
    lab_required = screening == 1 and lab == 1
    check("SYNTHETIC expert-only passes OR-reading", or_reading is True)
    check("SYNTHETIC expert-only fails lab-required reading", lab_required is False)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(a, b, w1, w2):
        return w1 * a + w2 * b

    x_hi = weighted(Fraction(9), Fraction(1), Fraction(9), Fraction(1))
    y_hi = weighted(Fraction(5), Fraction(5), Fraction(9), Fraction(1))
    x_lo = weighted(Fraction(9), Fraction(1), Fraction(1), Fraction(9))
    y_lo = weighted(Fraction(5), Fraction(5), Fraction(1), Fraction(9))
    check("SYNTHETIC X outranks Y under weighting (9,1)", x_hi > y_hi, f"{x_hi} > {y_hi}")
    check("SYNTHETIC Y outranks X under weighting (1,9)", x_lo < y_lo, f"{x_lo} < {y_lo}")


def main():
    if "--offline" in sys.argv:
        offline()
    else:
        live()
    total = PASS + FAIL
    if FAIL == 0 and PASS > 0:
        print(f"OVERALL: PASS ({PASS}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({PASS}/{total} checks, {FAIL} failed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
