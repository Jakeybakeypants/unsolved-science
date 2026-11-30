#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20451.

Catalog entry SOC-20451 ("Humanizing to Address the Grand Challenge of
Rising Inequalities: Leadership in a Post-COVID World", 2021, DOI
10.20935/al215) is graded tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review",
a boilerplate statement, and a pending verifier. This artifact:

  live mode (default): verifies the source identity (exact title + year)
    for DOI 10.20935/al215 via Crossref and OpenAlex. At least one
    provider must confirm; HTTP 429/404 count as SKIP (rate limit or
    unregistered DOI), not as failures.

  --offline mode: re-checks the catalog record itself and proves with
    labeled SYNTHETIC exact-fraction fixtures that the literal criteria
    give opposite verdicts under unstated pass bars, under the two
    readings of the "lab confirmation or expert review" disjunction,
    and under different stage weightings.

Python 3.12 standard library only. No claim is made about the source
paper's subject matter; all fixtures are synthetic and labeled as such.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.20935/al215"
EXPECTED_TITLE = (
    "Humanizing to Address the Grand Challenge of Rising Inequalities: "
    "Leadership in a Post-COVID World"
)
EXPECTED_YEAR = 2021
PROBLEM_ID = "SOC-20451"
SHARD_REL = "web/data/shards/social-sciences.json"

CROSSREF_URL = "https://api.crossref.org/works/" + DOI
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/" + DOI

USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:Jakeybakeypants@users.noreply.github.com)"


def fetch_json(url):
    """Return (status, payload). status is 'ok', 'skip', or 'fail'."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return "skip", None
        return "fail", None
    except Exception:
        return "fail", None


def norm_title(text):
    return " ".join(str(text).lower().replace("\u2019", "'").split())


def crossref_years(msg):
    years = []
    for key in ("published-print", "published-online", "published", "created"):
        node = msg.get(key)
        if isinstance(node, dict):
            parts = node.get("date-parts") or []
            if parts and parts[0]:
                years.append(parts[0][0])
    return years


def live_checks():
    results = []

    status, payload = fetch_json(CROSSREF_URL)
    if status == "ok" and payload:
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        years = crossref_years(msg)
        year_ok = EXPECTED_YEAR in years or (years and abs(years[0] - EXPECTED_YEAR) <= 1)
        ok = title_ok and year_ok
        results.append((
            "Crossref title+year for DOI " + DOI,
            ok,
            "CONFIRMED" if ok else "MISMATCH",
        ))
    elif status == "skip":
        results.append(("Crossref title+year for DOI " + DOI, None, "SKIP (404/429)"))
    else:
        results.append(("Crossref title+year for DOI " + DOI, False, "FAILED"))

    status, payload = fetch_json(OPENALEX_URL)
    if status == "ok" and payload:
        title_ok = norm_title(payload.get("title", "")) == norm_title(EXPECTED_TITLE)
        year_ok = payload.get("publication_year") == EXPECTED_YEAR
        ok = title_ok and year_ok
        results.append((
            "OpenAlex title+year for DOI " + DOI,
            ok,
            "CONFIRMED" if ok else "MISMATCH",
        ))
    elif status == "skip":
        results.append(("OpenAlex title+year for DOI " + DOI, None, "SKIP (404/429)"))
    else:
        results.append(("OpenAlex title+year for DOI " + DOI, False, "FAILED"))

    confirmed = sum(1 for _, ok, _ in results if ok is True)
    skipped = sum(1 for _, ok, _ in results if ok is None)
    failed = sum(1 for _, ok, _ in results if ok is False)
    for name, ok, verdict in results:
        print("[%s] %s: %s" % ("PASS" if ok else ("SKIP" if ok is None else "FAIL"), name, verdict))
    overall = confirmed >= 1 and failed == 0
    print("confirmed=%d skipped=%d failed=%d" % (confirmed, skipped, failed))
    print("OVERALL: %s" % ("PASS" if overall else "FAIL"))
    return 0 if overall else 1


def load_record():
    here = Path(__file__).resolve()
    # submissions/solutions/SOC-20451/artifacts/<file>.py -> repo root is 4 up.
    root = here.parents[4]
    data = json.loads((root / SHARD_REL).read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit("record %s not found in %s" % (PROBLEM_ID, SHARD_REL))


PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
    "sample_size", "assay", "control_group", "effect_size", "tolerance",
    "stage_weighting", "baseline", "seed", "statistical_test", "endpoint",
}
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "weighting", "baseline", "seed", "endpoint", "significance",
]


def offline_checks():
    checks = []

    def check(name, ok):
        checks.append((name, bool(ok)))
        print("[%s] %s" % ("PASS" if ok else "FAIL", name))

    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement", "")
    criteria = ver.get("criteria", "")
    text = (statement + " " + criteria).lower()

    check("record id is SOC-20451", rec.get("id") == PROBLEM_ID)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20451")
    check("criteria demand two-stage validation", "two-stage" in criteria.lower())
    check("criteria contain lab-vs-expert disjunction", "lab confirmation or expert review" in criteria.lower())
    check("verification object has zero pinning keys", not (set(ver.keys()) & PINNING_KEYS))
    for term in PINNING_TERMS:
        check("statement+criteria name no '%s'" % term, term not in text)
    check("entry self-flags community_audit_needed", rec.get("spec_audit") == "community_audit_needed")
    check("source URL is the DOI", (rec.get("sources") or [{}])[0].get("url") == "https://doi.org/" + DOI)

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions) ----
    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    s = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          two_stage(s, (Fraction(1, 2), Fraction(1, 2))))
    check("SYNTHETIC same scores fail strict bars (4/5, 3/4) -> opposite verdicts",
          not two_stage(s, (Fraction(4, 5), Fraction(3, 4))))
    hi = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage(hi, (Fraction(1, 2), Fraction(1, 2))) and two_stage(hi, (Fraction(4, 5), Fraction(3, 4))))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage(zero, (Fraction(1, 2), Fraction(1, 2))) and not two_stage(zero, (Fraction(4, 5), Fraction(3, 4))))

    # Disjunction readings: screening=1, lab=0, expert=1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= 1 and (lab >= 1 or expert >= 1)
    lab_required = screening >= 1 and lab >= 1
    check("SYNTHETIC expert-only submission passes OR-reading of criteria", or_reading)
    check("SYNTHETIC expert-only submission fails lab-required reading -> opposite verdicts",
          not lab_required)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(pair, w):
        return w[0] * pair[0] + w[1] * pair[1]

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    check("SYNTHETIC X>Y under weighting (9,1): 82>50", weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC X<Y under weighting (1,9): 18<50 -> rank flip", weighted(x, (1, 9)) < weighted(y, (1, 9)))

    passed = sum(1 for _, ok in checks if ok)
    overall = passed == len(checks)
    print("OVERALL: %s (%d/%d checks)" % ("PASS" if overall else "FAIL", passed, len(checks)))
    return 0 if overall else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description="SOC-20451 spec-audit artifact")
    parser.add_argument("--offline", action="store_true", help="run catalog + synthetic checks only")
    args = parser.parse_args(argv)
    if args.offline:
        return offline_checks()
    return live_checks()


if __name__ == "__main__":
    sys.exit(main())
