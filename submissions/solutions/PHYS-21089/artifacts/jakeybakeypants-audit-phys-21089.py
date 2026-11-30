#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21089 (Unsolved Science).

Catalog entry under audit: PHYS-21089 - "Mechanism of zeolites crystal
growth: new findings and open questions" (2016, DOI 10.1039/c5ce02286j).
The entry is graded tier3_hybrid_lab / protocol_peer_review with criteria
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review." and a pending
verifier (verifiers/pending/phys-21089), but the catalog entry pins no
hypothesis/claim, metric, dataset/materials system, threshold/pass bar,
protocol, or stage weighting. This artifact does NOT claim the source paper
lacks testable claims - it is a genuine experimental-science paper about
crystal-growth mechanisms. The loophole is in the catalog entry: as written,
no submission can be judged pass or fail, because every judging rule
(which claim, which metric, which bars, lab vs expert review, stage
weighting) is unstated.

Modes:
  live (default)  - verify DOI 10.1039/c5ce02286j title+year against
                    Crossref and OpenAlex. Require >=1 provider to confirm;
                    HTTP 429/404 or network errors count as SKIP, not FAIL.
  --offline       - catalog checks against web/data/shards/physical-sciences.json
                    plus labeled SYNTHETIC exact-fraction fixtures that prove
                    opposite pass/fail verdicts under different unstated bars.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1039/c5ce02286j"
EXPECTED_TITLE = "Mechanism of zeolites crystal growth: new findings and open questions"
EXPECTED_YEAR = 2016
PROBLEM_ID = "PHYS-21089"

USER_AGENT = "muse-unsolved-science-audit/1.0 (Jakeybakeypants)"


# ---------------------------------------------------------------- live mode

def _fetch_json(url, timeout=20):
    """Return (status, payload). status in {ok, skip}; payload dict or None."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT,
                                                "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # 429 (rate limit) / 404 (not registered with this provider) -> SKIP.
        return "skip", {"http_status": exc.code}
    except Exception as exc:  # network error, timeout, bad JSON -> SKIP.
        return "skip", {"error": repr(exc)}


def _norm_title(t):
    return " ".join(str(t).strip().lower().split()).rstrip(".")


def check_crossref():
    status, payload = _fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status != "ok":
        return "SKIP", f"Crossref unavailable ({payload})"
    msg = payload.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "issued", "published-print", "published-online", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and dp[0][0]:
            years.append(int(dp[0][0]))
    title_ok = _norm_title(title) == _norm_title(EXPECTED_TITLE)
    year_ok = EXPECTED_YEAR in years
    detail = f"title={title!r} years={years}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    if not title_ok:
        return "FAIL", detail
    return "FAIL", detail + " (year mismatch)"


def check_openalex():
    status, payload = _fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
    if status != "ok":
        return "SKIP", f"OpenAlex unavailable ({payload})"
    title = payload.get("title") or payload.get("display_name") or ""
    year = payload.get("publication_year")
    work_id = payload.get("id", "")
    cited = payload.get("cited_by_count")
    title_ok = _norm_title(title) == _norm_title(EXPECTED_TITLE)
    year_ok = (year == EXPECTED_YEAR)
    detail = f"id={work_id} title={title!r} year={year} cited_by={cited}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAIL", detail


def run_live():
    results = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        try:
            verdict, detail = fn()
        except Exception as exc:  # never crash the artifact on provider quirks
            verdict, detail = "SKIP", f"exception {exc!r}"
        print(f"[live] {name}: {verdict} - {detail}")
        results.append(verdict)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAIL")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"[live] summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


# -------------------------------------------------------------- offline mode

PINNING_KEYS = {
    "hypothesis", "claim", "metric", "dataset", "materials_system", "protocol",
    "threshold", "pass_bar", "pass_threshold", "sample_size", "measurement",
    "measurement_method", "stage_weighting", "weights", "baseline", "seed",
    "tolerance", "effect_size", "assay", "control_group", "target",
}

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "materials system", "protocol",
    "threshold", "pass bar", "pass threshold", "sample size", "measurement",
    "stage weighting", "weighting", "baseline", "seed", "tolerance",
    "effect size", "assay", "control group", "zeolite", "crystal growth",
    "crystallization", "synthesis",
]


def find_record():
    here = Path(__file__).resolve()
    # .../submissions/solutions/PHYS-21089/artifacts/<this file>
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def two_stage_verdict(screen, lab, expert, screen_bar, lab_bar, expert_bar,
                      reading):
    """reading='or': stage2 = lab OR expert. reading='lab': stage2 = lab."""
    if reading == "or":
        stage2 = (lab >= lab_bar) or (expert >= expert_bar)
    else:
        stage2 = (lab >= lab_bar)
    return (screen >= screen_bar) and stage2


def run_offline():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(f"[offline] {'PASS' if cond else 'FAIL'}: {name}")

    rec = find_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    # --- catalog checks: the entry as written pins nothing judgable ---
    check("record id matches", rec.get("id") == PROBLEM_ID)
    check("title matches expected", rec.get("title") == EXPECTED_TITLE)
    check("publication_year is 2016", rec.get("publication_year") == EXPECTED_YEAR)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review")
    check("verifier still pending",
          (ver.get("verifier_repo") or "").startswith("verifiers/pending/"))
    check("criteria demand two-stage validation",
          "two-stage" in criteria.lower())
    check("criteria leave lab-vs-expert-review unresolved (disjunction)",
          "experimental lab confirmation or expert review" in criteria.lower())
    check("verification object has zero pinning keys",
          not (PINNING_KEYS & set(ver.keys())))
    check("statement is boilerplate (no paper-specific content)",
          statement.startswith("Peer-reviewed open frontier"))
    text = (statement + " " + criteria).lower()
    missing = [t for t in PINNING_TERMS if t not in text]
    check("statement+criteria name no pinning term at all",
          len(missing) == len(PINNING_TERMS))
    check("entry itself flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src_urls = [s.get("url", "") for s in (rec.get("sources") or [])]
    check("source URL is the DOI under audit",
          any(DOI in u for u in src_urls))

    # --- SYNTHETIC fixtures: exact fractions, labeled synthetic. They model
    # a hypothetical submission scored on the two stages the criteria name
    # (in-silico screening, lab/expert stage). Because the entry states no
    # bars, the same synthetic scores flip verdicts under different bars.
    F = Fraction
    screen, lab, expert = F(7, 10), F(3, 5), F(9, 10)
    lenient = (F(1, 2), F(1, 2), F(1, 2))
    strict = (F(4, 5), F(3, 4), F(3, 4))
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage_verdict(screen, lab, expert, *lenient, "or"))
    check("SYNTHETIC: same scores fail strict bars (4/5, 3/4) - opposite verdict",
          not two_stage_verdict(screen, lab, expert, *strict, "or"))
    check("SYNTHETIC: control (9/10, 9/10) passes both bar sets",
          two_stage_verdict(F(9, 10), F(9, 10), F(9, 10), *lenient, "or")
          and two_stage_verdict(F(9, 10), F(9, 10), F(9, 10), *strict, "or"))
    check("SYNTHETIC: control (0, 0) fails both bar sets",
          not two_stage_verdict(F(0), F(0), F(0), *lenient, "or")
          and not two_stage_verdict(F(0), F(0), F(0), *strict, "or"))
    # Disjunction flip: expert-only submission (screen 1, lab 0, expert 1).
    check("SYNTHETIC: expert-only submission passes the OR-reading",
          two_stage_verdict(F(1), F(0), F(1), *lenient, "or"))
    check("SYNTHETIC: expert-only submission fails the lab-required reading",
          not two_stage_verdict(F(1), F(0), F(1), *lenient, "lab"))
    # Stage-weighting rank flip: X(9,1) vs Y(5,5) under weights (9,1) vs (1,9).
    def weighted(x, y, w1, w2):
        return w1 * x + w2 * y
    x_wide = weighted(F(9), F(1), F(9), F(1))   # 82
    y_wide = weighted(F(5), F(5), F(9), F(1))   # 50
    x_narrow = weighted(F(9), F(1), F(1), F(9))  # 18
    y_narrow = weighted(F(5), F(5), F(1), F(9))  # 50
    check("SYNTHETIC: X beats Y under screening-heavy weighting (82 > 50)",
          x_wide > y_wide)
    check("SYNTHETIC: X loses to Y under lab-heavy weighting (18 < 50) - rank flip",
          x_narrow < y_narrow)

    passed = sum(1 for _, ok in checks if ok)
    print(f"[offline] {passed}/{len(checks)} checks passed")
    ok = passed == len(checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(checks)} checks)")
    return 0 if ok else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="run offline catalog checks + synthetic fixtures")
    args = parser.parse_args()
    return run_offline() if args.offline else run_live()


if __name__ == "__main__":
    sys.exit(main())
