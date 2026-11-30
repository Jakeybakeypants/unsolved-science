#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20232 (Unsolved Science).

SOC-20232 -- "Systems biology, big science and grand challenges"
(2013, DOI 10.1057/biosoc.2013.27) is cataloged as tier3_hybrid_lab /
protocol_peer_review with a pending verifier. This artifact demonstrates
the concrete failure in the catalog entry:

* the verification object carries zero pinning keys (only adapter,
  compute_runs_on, criteria, tier, verifier_repo);
* the boilerplate statement plus the tier3 criteria name no hypothesis,
  metric, dataset, threshold, pass bar, or protocol -- not even a subject
  term from the paper's own title;
* the criteria leave both stage pass bars, the "lab confirmation OR
  expert review" disjunction, and the stage weighting unspecified, so
  the same candidate receives opposite verdicts under equally literal
  readings (proved below with exact-fraction fixtures).

Live mode (default): verifies the source identity (title + year) against
Crossref and OpenAlex for DOI 10.1057/biosoc.2013.27. HTTP 429/404 and
network errors count as SKIP; at least one provider must CONFIRM.
Offline mode (--offline): catalog checks + synthetic fixtures only.

All fixtures are SYNTHETIC exact-rational constructions, labeled as such;
they demonstrate properties of the acceptance criteria, not of any real
submission. Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20232"
DOI = "10.1057/biosoc.2013.27"
EXPECTED_TITLE = "Systems biology, big science and grand challenges"
EXPECTED_YEAR = 2013
SHARD = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "social-sciences.json"

EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20232"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
EXPECTED_VERIFICATION_KEYS = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population",
]
SUBJECT_TERMS = ["systems biology", "big science", "grand challenge", "biology", "science"]

CHECKS = []  # (name, ok)


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return ok


def norm_title(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def load_record():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record SOC-20232 exists in social-sciences shard", rec is not None):
        return
    v = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = v.get("criteria") or ""
    haystack = (statement + " " + criteria).lower()

    check("status is open", rec.get("status") == "open")
    check("tier is tier3_hybrid_lab", v.get("tier") == EXPECTED_TIER)
    check("adapter is protocol_peer_review", v.get("adapter") == EXPECTED_ADAPTER)
    check("verifier is pending (verifiers/pending/soc-20232)", v.get("verifier_repo") == EXPECTED_VERIFIER)
    check("verification object has exactly the 5 non-pinning keys",
          set(v.keys()) == EXPECTED_VERIFICATION_KEYS)
    check("criteria text is the unpinned tier3 boilerplate", criteria == EXPECTED_CRITERIA)
    check("statement is boilerplate ('Peer-reviewed open frontier' + 'Ready for anti-loophole')",
          "Peer-reviewed open frontier" in statement and "Ready for anti-loophole" in statement)
    present = [t for t in PINNING_TERMS if t in haystack]
    check(f"statement+criteria name no pinning term (present={present})", present == [])
    subj = [t for t in SUBJECT_TERMS if t in haystack]
    check(f"statement+criteria name no subject term (present={subj})", subj == [])
    check("entry self-flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src = (rec.get("sources") or [{}])[0].get("url")
    check("source URL is the DOI", src == f"https://doi.org/{DOI}")
    check("publication_year is 2013", rec.get("publication_year") == EXPECTED_YEAR)


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0 (mailto:audit@example.org)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception:
        return None, None


def crossref_years(msg):
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        v = msg.get(key)
        if isinstance(v, dict) and v.get("date-parts") and v["date-parts"][0]:
            years.append(v["date-parts"][0][0])
    return years


def live_checks():
    confirmed = skipped = failed = 0

    status, data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status in (429, 404) or data is None:
        print(f"[SKIP] Crossref lookup unavailable (status={status})")
        skipped += 1
    else:
        msg = data.get("message") or {}
        titles = msg.get("title") or []
        years = crossref_years(msg)
        title_ok = bool(titles) and norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if check(f"Crossref confirms title+year (years={years})", title_ok and year_ok):
            confirmed += 1
        else:
            failed += 1

    status, data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if status in (429, 404) or data is None:
        print(f"[SKIP] OpenAlex lookup unavailable (status={status})")
        skipped += 1
    else:
        title_ok = norm_title(data.get("display_name") or "") == norm_title(EXPECTED_TITLE)
        year = data.get("publication_year")
        year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
        if check(f"OpenAlex confirms title+year (id={data.get('id')}, year={year})", title_ok and year_ok):
            confirmed += 1
        else:
            failed += 1

    check(f"at least one provider confirmed (confirmed={confirmed} skipped={skipped} failed={failed})",
          confirmed >= 1 and failed == 0)


def verdict(stage1, stage2, bar1, bar2):
    """Literal two-stage reading: both stage scores must meet their bars."""
    return stage1 >= bar1 and stage2 >= bar2


def synthetic_fixtures():
    print("--- SYNTHETIC exact-fraction fixtures (constructed; not real submissions) ---")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    check("SYNTHETIC candidate (7/10, 3/5) passes lenient bars (1/2, 1/2)",
          verdict(*cand, *lenient) is True)
    check("SYNTHETIC candidate (7/10, 3/5) fails strict bars (4/5, 3/4) -> opposite verdicts",
          verdict(*cand, *strict) is False)

    strong = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar pairs",
          verdict(*strong, *lenient) and verdict(*strong, *strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar pairs",
          not verdict(*zero, *lenient) and not verdict(*zero, *strict))

    # "lab confirmation OR expert review": stage2 score under the two readings.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    bar1, bar2 = lenient
    or_reading = screening >= bar1 and max(lab, expert) >= bar2
    lab_required = screening >= bar1 and lab >= bar2
    check("SYNTHETIC expert-only submission passes OR-reading, fails lab-required reading",
          or_reading is True and lab_required is False)

    # Stage weighting: weighted total flips the ranking of X vs Y.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    w_a = (Fraction(9, 10), Fraction(1, 10))
    w_b = (Fraction(1, 10), Fraction(9, 10))
    tot = lambda c, w: c[0] * w[0] + c[1] * w[1]
    check("SYNTHETIC rank flip: X beats Y under stage weights (9,1)/10 (41/50 > 1/2)",
          tot(x, w_a) == Fraction(41, 50) and tot(x, w_a) > tot(y, w_a))
    check("SYNTHETIC rank flip: X loses to Y under stage weights (1,9)/10 (9/50 < 1/2)",
          tot(x, w_b) == Fraction(9, 50) and tot(x, w_b) < tot(y, w_b))


def main():
    offline = "--offline" in sys.argv[1:]
    catalog_checks()
    if offline:
        print("--- offline mode: live source check skipped ---")
    else:
        live_checks()
    synthetic_fixtures()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    print(f"OVERALL: {'PASS' if passed == total else 'FAIL'} ({passed}/{total} checks)")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
