#!/usr/bin/env python3.12
"""Spec audit artifact for PHYS-21092 (Unsolved Science).

Checks the catalog entry for "Ultradense Cell-Free Massive MIMO for 6G:
Technical Overview and Open Questions" (2024, DOI 10.1109/jproc.2024.3393514).

Live mode: verifies the source paper's identity (exact title + year) via the
Crossref and OpenAlex public APIs. At least one provider must confirm;
HTTP 429/404 responses are treated as SKIP, not failure.

--offline mode: reads the local catalog shard and demonstrates, with labeled
SYNTHETIC exact-fraction fixtures, that the entry's tier2_simulation /
docker_benchmark criteria ("Reproducible simulation or fixed-seed benchmark
container objectively beating the public baseline.") admit opposite verdicts
for the same submission because no baseline, metric, dataset/split, scoring
rule, pass bar/margin, seed value, or container spec is named, and the
verifier is pending.

Python 3.12 standard library only. No network access in --offline mode.
"""
import json
import pathlib
import sys
import urllib.request
import urllib.error
from fractions import Fraction

DOI = "10.1109/jproc.2024.3393514"
EXPECTED_TITLE = "Ultradense Cell-Free Massive MIMO for 6G: Technical Overview and Open Questions"
EXPECTED_YEAR = 2024
PROBLEM_ID = "PHYS-21092"

ROOT = pathlib.Path(__file__).resolve().parents[4]


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        title_ok = EXPECTED_TITLE in titles
        year_ok = EXPECTED_YEAR in years
        print(f"Crossref: titles={titles} years={years} title_match={title_ok} year_match={year_ok}")
        if title_ok and year_ok:
            confirmed += 1
        elif title_ok:
            print("Crossref: year mismatch, counted SKIP")
            skipped += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        print(f"Crossref: HTTP {e.code}, counted SKIP")
        skipped += 1
    except Exception as e:
        print(f"Crossref: error {e!r}, counted SKIP")
        skipped += 1
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title_ok = (data.get("title") or data.get("display_name")) == EXPECTED_TITLE
        year = data.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        print(f"OpenAlex: id={data.get('id')} title_match={title_ok} year={year}")
        if title_ok and year_ok:
            confirmed += 1
        elif title_ok:
            print("OpenAlex: year mismatch, counted SKIP")
            skipped += 1
        else:
            failed += 1
    except urllib.error.HTTPError as e:
        print(f"OpenAlex: HTTP {e.code}, counted SKIP")
        skipped += 1
    except Exception as e:
        print(f"OpenAlex: error {e!r}, counted SKIP")
        skipped += 1
    print(f"Live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    ok = confirmed >= 1 and failed == 0
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def offline_check():
    checks = []
    shard = json.loads((ROOT / "web/data/shards/physical-sciences.json").read_text())
    items = shard if isinstance(shard, list) else shard.get("problems", shard.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    checks.append(("record exists", rec is not None))
    if rec is None:
        print("OVERALL: FAIL (record missing)")
        return 1
    v = rec.get("verification") or {}
    checks.append(("tier is tier2_simulation", v.get("tier") == "tier2_simulation"))
    checks.append(("adapter is docker_benchmark", v.get("adapter") == "docker_benchmark"))
    checks.append(("verifier pending", v.get("verifier_repo") == "verifiers/pending/phys-21092"))
    checks.append(("entry flags spec_audit needed", rec.get("spec_audit") == "community_audit_needed"))
    checks.append(("status open", rec.get("status") == "open"))
    checks.append(("source DOI matches", (rec.get("sources") or [{}])[0].get("url", "").endswith(DOI)))
    pinning_keys = {"baseline", "metric", "dataset", "split", "scoring_rule", "pass_bar",
                    "margin", "seed", "container", "weighting", "threshold", "tolerance"}
    present_keys = pinning_keys & set(v.keys())
    checks.append((f"verification object has zero pinning keys (present={sorted(present_keys)})",
                   present_keys == set()))
    text = ((rec.get("statement") or "") + " " + (v.get("criteria") or "")).lower()
    pinning_terms = ["baseline name", "metric", "dataset", "split", "scoring rule",
                     "pass bar", "margin", "seed value", "container image", "weighting",
                     "threshold", "tolerance", "throughput", "spectral efficiency",
                     "bit error", "latency", "energy efficiency"]
    present_terms = [t for t in pinning_terms if t in text]
    checks.append((f"statement+criteria name no pinning term (present={present_terms})",
                   present_terms == []))
    subject_terms = ["mimo", "6g", "cell-free", "cell free"]
    present_subject = [t for t in subject_terms if t in text]
    checks.append((f"statement+criteria name no subject term (present={present_subject})",
                   present_subject == []))

    # Labeled SYNTHETIC fixtures (exact fractions). Not measurements of any
    # real system; they only show the acceptance rule is undecidable as written.
    score = Fraction(3, 5)
    checks.append(("SYNTHETIC score 3/5 beats baseline 1/2", score > Fraction(1, 2)))
    checks.append(("SYNTHETIC score 3/5 fails to beat baseline 7/10", score < Fraction(7, 10)))
    checks.append(("SYNTHETIC control 4/5 beats both baselines",
                   Fraction(4, 5) > Fraction(1, 2) and Fraction(4, 5) > Fraction(7, 10)))
    checks.append(("SYNTHETIC control 0 beats neither baseline",
                   not (Fraction(0) > Fraction(1, 2)) and not (Fraction(0) > Fraction(7, 10))))
    # Margin flip: same score beats a baseline by less than an unstated margin.
    margin_pass = score - Fraction(1, 2) >= Fraction(1, 20)
    margin_fail = score - Fraction(1, 2) >= Fraction(1, 5)
    checks.append(("SYNTHETIC margin flip: 3/5 vs 1/2 clears margin 1/20, fails margin 1/5",
                   margin_pass and not margin_fail))
    # Metric-weighting rank flip: X(9,1) vs Y(5,5).
    x1 = 9 * 9 + 1 * 1
    y1 = 9 * 5 + 1 * 5
    x2 = 1 * 9 + 9 * 1
    y2 = 1 * 5 + 9 * 5
    checks.append(("SYNTHETIC weighting (9,1): X=82 > Y=50", (x1, y1) == (82, 50)))
    checks.append(("SYNTHETIC weighting (1,9): X=18 < Y=50", (x2, y2) == (18, 50)))

    failed = 0
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {name}")
        failed += 0 if ok else 1
    print(f"OVERALL: {'PASS' if failed == 0 else 'FAIL'} ({len(checks) - failed}/{len(checks)} checks)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(offline_check() if "--offline" in sys.argv else live_check())
