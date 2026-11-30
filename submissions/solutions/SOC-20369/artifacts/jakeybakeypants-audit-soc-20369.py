#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20369 (Unsolved Science).

Catalog entry SOC-20369 ("Measuring the Grand Challenge of the Digital
Transformation of Society: Practices for Operationalizing Robust Action
Strategies", 2022, DOI 10.1109/tem.2022.3212283) is graded
tier3_hybrid_lab / protocol_peer_review with criteria "Two-stage
validation: reproducible in-silico / analytical screening followed by
experimental lab confirmation or expert review", yet the entry names no
hypothesis, metric, dataset, threshold, pass bar, or protocol, and the
verifier is verifiers/pending/soc-20369.

Modes:
  live (default): verify the source identity (exact title + year) via
                  Crossref and OpenAlex. HTTP 429/404 count as SKIP;
                  at least one provider must confirm.
  --offline:      deterministic, network-free. Catalog checks read the
                  shard record; exact-fraction fixtures (labeled
                  SYNTHETIC) prove the literal criteria give opposite
                  verdicts under unstated bars/readings.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS"
on success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1109/tem.2022.3212283"
TITLE = (
    "Measuring the Grand Challenge of the Digital Transformation of "
    "Society: Practices for Operationalizing Robust Action Strategies"
)
YEAR = 2022
PROBLEM_ID = "SOC-20369"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(s):
    return " ".join(str(s).lower().replace(":", " ").replace("-", " ").split())


def live():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        cr = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = cr.get("title") or []
        years = []
        for key in ("published-print", "published-online", "published", "issued"):
            dp = (cr.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        ok = bool(titles) and norm_title(titles[0]) == norm_title(TITLE) and YEAR in years
        # Print year may be one later than the online/catalog year
        # (Crossref reports 2023 here; catalog/OpenAlex year is 2022).
        print_year_note = ""
        if not ok and titles and norm_title(titles[0]) == norm_title(TITLE) and (YEAR + 1) in years:
            ok = True
            print_year_note = f" (print year {YEAR + 1} vs online/catalog year {YEAR})"
        if ok:
            confirmed += 1
            check("crossref identity", True, f"title match, years={years}{print_year_note}")
        else:
            failed += 1
            check("crossref identity", False, f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"SKIP: crossref HTTP {e.code}")
        else:
            failed += 1
            check("crossref identity", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.
        skipped += 1
        print(f"SKIP: crossref error {e}")

    # OpenAlex
    try:
        oa = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        ok = (
            norm_title(oa.get("title") or oa.get("display_name") or "") == norm_title(TITLE)
            and oa.get("publication_year") == YEAR
        )
        if ok:
            confirmed += 1
            check(
                "openalex identity",
                True,
                f"id={oa.get('id')} year={oa.get('publication_year')} cited_by={oa.get('cited_by_count')}",
            )
        else:
            failed += 1
            check("openalex identity", False, f"title={oa.get('title')} year={oa.get('publication_year')}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"SKIP: openalex HTTP {e.code}")
        else:
            failed += 1
            check("openalex identity", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"SKIP: openalex error {e}")

    ok = confirmed >= 1 and failed == 0
    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def catalog_record():
    here = Path(__file__).resolve()
    shard = here.parents[4] / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline():
    rec = catalog_record()
    if rec is None:
        check("catalog record present", False, f"{PROBLEM_ID} not found in shard")
        print("OVERALL: FAIL")
        return 1

    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog record present", True)
    check("title matches source title", rec.get("title") == TITLE)
    check("publication year 2022", rec.get("publication_year") == YEAR)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20369",
        str(ver.get("verifier_repo")),
    )
    pinning_keys = {
        "hypothesis", "metric", "dataset", "threshold", "pass_bar",
        "protocol", "baseline", "tolerance", "seed", "stage_weighting",
    }
    check(
        "verification object has zero pinning keys",
        pinning_keys.isdisjoint(set(ver.keys())),
        f"keys={sorted(ver.keys())}",
    )
    pinning_terms = [
        "hypothesis", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group",
        "effect size", "tolerance", "stage weighting", "baseline",
    ]
    found = [t for t in pinning_terms if t in text]
    check(
        "statement+criteria name no pinning term",
        not found,
        f"found={found}" if found else "none of " + "/".join(pinning_terms),
    )
    check(
        "statement is boilerplate (no paper-specific claim)",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:60],
    )

    # ---- SYNTHETIC exact-fraction fixtures (illustrative only) ----
    print("SYNTHETIC fixtures below use exact fractions; they model the "
          "literal criteria text, not the source paper's subject matter.")

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    s = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage(s, lenient) is True)
    check("SYNTHETIC: same scores fail strict bars (4/5, 3/4) -> opposite verdict",
          two_stage(s, strict) is False)
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control: (9/10, 9/10) passes both bar sets",
          two_stage(hi, lenient) and two_stage(hi, strict))
    check("SYNTHETIC control: (0, 0) fails both bar sets",
          not two_stage(lo, lenient) and not two_stage(lo, strict))

    def or_reading(screen, lab, expert, bar=Fraction(1, 2)):
        return screen >= bar and (lab >= bar or expert >= bar)

    def lab_required(screen, lab, expert, bar=Fraction(1, 2)):
        return screen >= bar and lab >= bar

    expert_only = (Fraction(1), Fraction(0), Fraction(1))  # screen, lab, expert
    check("SYNTHETIC: expert-only submission passes OR-reading of criteria",
          or_reading(*expert_only) is True)
    check("SYNTHETIC: expert-only submission fails lab-required reading -> opposite verdict",
          lab_required(*expert_only) is False)

    def weighted(x, w):
        return x[0] * w[0] + x[1] * w[1]

    X = (9, 1)
    Y = (5, 5)
    check("SYNTHETIC: weighting (9,1) ranks X>Y (82>50)",
          weighted(X, (9, 1)) == 82 and weighted(Y, (9, 1)) == 50
          and weighted(X, (9, 1)) > weighted(Y, (9, 1)))
    check("SYNTHETIC: weighting (1,9) ranks X<Y (18<50) -> rank flip",
          weighted(X, (1, 9)) == 18 and weighted(Y, (1, 9)) == 50
          and weighted(X, (1, 9)) < weighted(Y, (1, 9)))

    passed = sum(1 for _, ok in results if ok)
    ok = passed == len(results)
    print(f"offline summary: {passed}/{len(results)} checks passed")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv[1:]:
        sys.exit(offline())
    sys.exit(live())
