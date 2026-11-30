#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20360 (Unsolved Science).

SOC-20360 catalogs "A Grand Challenge for Personality and Social Psychology:
Competition, Cooperation, or Co-existence?" (Frontiers in Psychology, 2020,
DOI 10.3389/fpsyg.2020.01570) as tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review", verifier
verifiers/pending/soc-20360.

Live mode (default): verify the source identity (title + year) via Crossref
and OpenAlex. At least one provider must confirm; HTTP 429/404 or network
errors are treated as SKIP for that provider.

Offline mode (--offline): check the catalog record itself and run exact,
labeled SYNTHETIC fixtures proving the acceptance spec yields opposite
verdicts under unstated pass bars, the unresolved lab-vs-expert-review
disjunction, and unspecified stage weighting.

All fixtures are SYNTHETIC. No claim about personality or social psychology
is made; this artifact audits only the acceptance specification.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on
success; exit 1 and print "OVERALL: FAIL" otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.3389/fpsyg.2020.01570"
EXPECTED_TITLE_FRAGMENT = "Grand Challenge for Personality and Social Psychology"
EXPECTED_YEAR = 2020
PROBLEM_ID = "SOC-20360"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = " ".join(msg.get("title", []))
        year = None
        for key in ("published-print", "published-online", "published", "issued"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok = EXPECTED_TITLE_FRAGMENT.lower() in title.lower() and year == EXPECTED_YEAR
        print(f"Crossref: title={title!r} year={year}")
        check("Crossref title+year", ok)
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"Crossref: SKIP (HTTP {e.code})")
    except Exception as e:  # network, parse, etc.
        print(f"Crossref: SKIP ({type(e).__name__}: {e})")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = EXPECTED_TITLE_FRAGMENT.lower() in title.lower() and year == EXPECTED_YEAR
        print(f"OpenAlex: id={data.get('id')} title={title!r} year={year} cited_by={data.get('cited_by_count')}")
        check("OpenAlex title+year", ok)
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        print(f"OpenAlex: SKIP (HTTP {e.code})")
    except Exception as e:
        print(f"OpenAlex: SKIP ({type(e).__name__}: {e})")
    check("at least one provider confirms source identity", confirmed >= 1,
          f"{confirmed} provider(s) confirmed")


def load_catalog_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_catalog_record()
    check("catalog record SOC-20360 found", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    print(f"tier={ver.get('tier')} adapter={ver.get('adapter')} verifier={ver.get('verifier_repo')}")
    print(f"statement={statement!r}")
    print(f"criteria={criteria!r}")
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending (not implemented)",
          ver.get("verifier_repo") == "verifiers/pending/soc-20360")
    check("criteria demand two-stage validation", "Two-stage validation" in criteria)
    check("criteria contain lab-vs-expert-review disjunction",
          "experimental lab confirmation or expert review" in criteria)
    pinning_keys = {"metric", "threshold", "pass_bar", "pass_threshold", "tolerance",
                    "dataset", "hypothesis", "protocol", "baseline", "benchmark"}
    present = pinning_keys & set(ver.keys())
    check("verification object has zero pinning keys", not present,
          f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).lower()
    # Word-boundary match: the boilerplate word "benchmarking" (a generic
    # activity in a list) does not pin a benchmark; a pinned element would
    # appear as the term itself (e.g. a named metric, dataset, threshold).
    pinning_terms = ["hypothesis", "metric", "dataset", "threshold", "pass bar",
                     "tolerance", "sample size", "assay", "control group",
                     "effect size", "benchmark", "baseline", "weighting"]
    named = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning term", not named, f"named={named}")


def two_stage_verdict(stage1, stage2, bar1, bar2):
    """Both stages must meet their bars (exact Fraction arithmetic)."""
    return stage1 >= bar1 and stage2 >= bar2


def synthetic_fixtures():
    print("--- SYNTHETIC fixtures (exact fractions; no empirical claim) ---")
    F = Fraction
    # (1) Unstated pass bars flip the verdict on identical evidence.
    s = (F(7, 10), F(3, 5))
    lenient = two_stage_verdict(s[0], s[1], F(1, 2), F(1, 2))
    strict = two_stage_verdict(s[0], s[1], F(4, 5), F(3, 4))
    check("SYNTHETIC scores (7/10,3/5) pass lenient bars (1/2,1/2)", lenient is True)
    check("SYNTHETIC scores (7/10,3/5) fail strict bars (4/5,3/4)", strict is False)
    check("SYNTHETIC opposite verdicts on identical evidence", lenient != strict)
    # Controls: strong submission passes both bar sets; empty fails both.
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage_verdict(F(9, 10), F(9, 10), F(1, 2), F(1, 2)) and
          two_stage_verdict(F(9, 10), F(9, 10), F(4, 5), F(3, 4)))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage_verdict(F(0), F(0), F(1, 2), F(1, 2)) and
          not two_stage_verdict(F(0), F(0), F(4, 5), F(3, 4)))
    # (2) Unresolved disjunction: expert-only submission.
    lab, expert = F(0), F(1)
    or_reading = (lab >= F(1, 2)) or (expert >= F(1, 2))   # "lab confirmation or expert review"
    lab_required = lab >= F(1, 2)
    check("SYNTHETIC expert-only (lab=0, expert=1) passes OR-reading", or_reading is True)
    check("SYNTHETIC expert-only (lab=0, expert=1) fails lab-required reading",
          lab_required is False)
    # (3) Unspecified stage weighting flips ranking.
    X = (F(9), F(1))
    Y = (F(5), F(5))

    def weighted(sub, w):
        return w[0] * sub[0] + w[1] * sub[1]

    screen_heavy = (F(9), F(1))
    confirm_heavy = (F(1), F(9))
    x1, y1 = weighted(X, screen_heavy), weighted(Y, screen_heavy)
    x2, y2 = weighted(X, confirm_heavy), weighted(Y, confirm_heavy)
    print(f"screen-heavy weights: X={x1} Y={y1}; confirm-heavy weights: X={x2} Y={y2}")
    check("SYNTHETIC X>Y under screening-heavy weighting (82>50)", x1 > y1)
    check("SYNTHETIC X<Y under confirmation-heavy weighting (18<50)", x2 < y2)
    check("SYNTHETIC rank flip from unspecified weighting", (x1 > y1) and (x2 < y2))


def main(argv):
    if "--offline" in argv:
        catalog_checks()
        synthetic_fixtures()
    else:
        live_checks()
        catalog_checks()
        synthetic_fixtures()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing check(s): {FAILURES})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
