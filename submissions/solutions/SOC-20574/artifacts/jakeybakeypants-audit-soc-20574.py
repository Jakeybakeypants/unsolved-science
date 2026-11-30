#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20574.

"Estimating the Size of the Shadow Economy: Methods, Problems and Open Questions"
(2016, DOI 10.2139/ssrn.2750303).

The catalog entry grades this literature/methods paper as tier2_simulation /
docker_benchmark with criteria "Reproducible simulation or fixed-seed benchmark
container objectively beating the public baseline." and verifier
verifiers/pending/soc-20574. The entry pins no baseline, metric, dataset, split,
scoring rule, pass bar/margin, seed value, or container spec, so the literal
criteria give opposite verdicts under unstated bars.

Modes:
  live (default): verify the DOI's title+year via Crossref and OpenAlex
                  (require >=1 provider to confirm; 429/404 -> SKIP).
  --offline:      catalog-record checks + labeled SYNTHETIC exact-fraction
                  fixtures proving the verdict flips. No network access.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20574"
DOI = "10.2139/ssrn.2750303"
EXPECTED_TITLE = "Estimating the Size of the Shadow Economy: Methods, Problems and Open Questions"
EXPECTED_YEAR = 2016
EXPECTED_TIER = "tier2_simulation"
EXPECTED_ADAPTER = "docker_benchmark"
EXPECTED_VERIFIER = "verifiers/pending/soc-20574"
EXPECTED_CRITERIA = ("Reproducible simulation or fixed-seed benchmark container "
                     "objectively beating the public baseline.")
SHARD_REL = "web/data/shards/social-sciences.json"

# Terms that would pin a benchmark target. None may appear in the entry's
# statement+criteria if the audit's premise (no pinned target) is to hold.
PINNING_TERMS = [
    "dataset", "metric", "score", "scoring", "split", "threshold", "tolerance",
    "margin", "weighting", "mae", "rmse", "accuracy", "f1", "auroc", "auprc",
    "mean absolute", "root mean", "pass bar", "ground truth", "test set",
    "validation set", "training set", "container image", "dockerfile",
]
SUBJECT_TERMS = ["shadow economy", "gdp", "informal economy", "tax evasion",
                 "mimic", "currency demand"]
PINNING_KEYS = {"baseline", "metric", "dataset", "split", "scoring_rule",
                "pass_bar", "margin", "seed", "container", "threshold",
                "tolerance", "weighting"}

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def repo_root():
    # submissions/solutions/SOC-20574/artifacts/<this file> -> repo root is 4 up.
    return Path(__file__).resolve().parents[4]


def load_record():
    shard = repo_root() / SHARD_REL
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else (data.get("items") or data.get("problems") or [])
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(rec):
    ok = True
    ok &= check("catalog record exists", rec is not None, PROBLEM_ID)
    if rec is None:
        return False
    ok &= check("status is open", rec.get("status") == "open", str(rec.get("status")))
    ok &= check("title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title", "")[:60])
    ok &= check("publication_year is 2016", rec.get("publication_year") == EXPECTED_YEAR,
                str(rec.get("publication_year")))
    src_urls = [s.get("url", "") for s in (rec.get("sources") or [])]
    ok &= check("source DOI present", any(DOI in u for u in src_urls), ";".join(src_urls))
    v = rec.get("verification") or {}
    ok &= check("tier is tier2_simulation", v.get("tier") == EXPECTED_TIER, str(v.get("tier")))
    ok &= check("adapter is docker_benchmark", v.get("adapter") == EXPECTED_ADAPTER,
                str(v.get("adapter")))
    ok &= check("verifier is pending", v.get("verifier_repo") == EXPECTED_VERIFIER,
                str(v.get("verifier_repo")))
    ok &= check("criteria text matches", v.get("criteria") == EXPECTED_CRITERIA,
                (v.get("criteria") or "")[:60])
    extra_keys = set(v.keys()) & PINNING_KEYS
    ok &= check("verification object has zero pinning keys", not extra_keys,
                f"keys={sorted(v.keys())}")
    text = ((rec.get("statement") or "") + " " + (v.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    ok &= check("statement+criteria name no pinning term", not present, f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    ok &= check("statement+criteria name no subject term", not present_subj,
                f"present={present_subj}")
    return ok


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures (not real benchmark results).

    They show that the literal tier2 criterion ("objectively beating the public
    baseline") is undecidable as written: the same submission passes or fails
    depending on which unstated baseline, margin, or metric weighting a grader
    picks, and the ranking of two submissions flips with the weighting.
    """
    print("-- SYNTHETIC fixtures (illustrative exact fractions, not real data) --")
    ok = True

    def beats(score, baseline):
        return score > baseline

    score = Fraction(3, 5)
    ok &= check("SYNTHETIC score 3/5 beats unstated baseline 1/2",
                beats(score, Fraction(1, 2)) is True)
    ok &= check("SYNTHETIC score 3/5 fails unstated baseline 7/10",
                beats(score, Fraction(7, 10)) is False)
    ok &= check("SYNTHETIC control 4/5 beats both baselines",
                beats(Fraction(4, 5), Fraction(1, 2)) and beats(Fraction(4, 5), Fraction(7, 10)))
    ok &= check("SYNTHETIC control 0 beats neither baseline",
                not beats(Fraction(0), Fraction(1, 2)) and not beats(Fraction(0), Fraction(7, 10)))

    gap = score - Fraction(1, 2)  # 1/10
    ok &= check("SYNTHETIC margin flip: gap 1/10 clears margin 1/20",
                gap >= Fraction(1, 20))
    ok &= check("SYNTHETIC margin flip: gap 1/10 fails margin 1/5",
                gap < Fraction(1, 5))

    def weighted(pair, weights):
        return pair[0] * weights[0] + pair[1] * weights[1]

    x, y = (9, 1), (5, 5)
    ok &= check("SYNTHETIC rank flip under weighting (9,1): X=82 > Y=50",
                weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
                and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    ok &= check("SYNTHETIC rank flip under weighting (1,9): X=18 < Y=50",
                weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
                and weighted(x, (1, 9)) < weighted(y, (1, 9)))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join((t or "").split()).casefold()


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = fetch_json(url).get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            print(f"[PASS] Crossref confirms DOI title+year -- years={years}")
            confirmed += 1
        elif title_ok:
            print(f"[SKIP] Crossref title match but year mismatch -- years={years}")
            skipped += 1
        else:
            print(f"[FAIL] Crossref title mismatch -- titles={titles}")
            failed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] Crossref HTTP {e.code} for DOI")
        skipped += 1
    except Exception as e:  # network error etc.
        print(f"[SKIP] Crossref error: {e}")
        skipped += 1

    # OpenAlex (by DOI)
    oa_url = "https://api.openalex.org/works/" + urllib.parse.quote(
        "https://doi.org/" + DOI, safe="")
    try:
        work = fetch_json(oa_url)
        title_ok = norm_title(work.get("display_name")) == norm_title(EXPECTED_TITLE)
        year_ok = work.get("publication_year") == EXPECTED_YEAR
        wid = (work.get("id") or "").rsplit("/", 1)[-1]
        if title_ok and year_ok:
            print(f"[PASS] OpenAlex ({wid}) confirms DOI title+year")
            confirmed += 1
        elif title_ok:
            print(f"[SKIP] OpenAlex ({wid}) title match but year={work.get('publication_year')}")
            skipped += 1
        else:
            print(f"[FAIL] OpenAlex title mismatch -- {work.get('display_name')}")
            failed += 1
    except urllib.error.HTTPError as e:
        print(f"[SKIP] OpenAlex HTTP {e.code} for DOI")
        skipped += 1
    except Exception as e:
        print(f"[SKIP] OpenAlex error: {e}")
        skipped += 1

    ok = check("live: >=1 provider confirms, 0 failed",
               confirmed >= 1 and failed == 0,
               f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="skip network; run catalog checks + synthetic fixtures only")
    args = ap.parse_args()

    rec = load_record()
    ok = catalog_checks(rec)
    ok &= synthetic_fixtures()
    if not args.offline:
        ok &= live_checks()

    total = len(CHECKS)
    passed = sum(1 for _, o, _ in CHECKS if o)
    if ok and passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
