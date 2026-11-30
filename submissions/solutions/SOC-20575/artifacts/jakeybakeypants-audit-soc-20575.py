#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20575 (Unsolved Science).

Problem: SOC-20575 — "Vulnerability and Physical, Cognitive, and Behavioral
Impairment: Model Extensions and Open Questions" (2014,
DOI 10.1177/0276146714527766). Catalog: tier3_hybrid_lab /
protocol_peer_review, verifier verifiers/pending/soc-20575.

Modes:
  (default)  Live: catalog checks + live DOI identity check via Crossref
             and OpenAlex (>=1 provider must confirm; 429/404 = SKIP).
  --offline  Catalog checks + labeled SYNTHETIC exact-fraction fixtures
             proving that the catalog entry's literal tier3 criteria admit
             opposite verdicts under unstated pass bars, an unresolved
             lab-vs-expert-review disjunction, and unspecified stage
             weighting.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20575"
EXPECTED_TITLE = (
    "Vulnerability and Physical, Cognitive, and Behavioral Impairment: "
    "Model Extensions and Open Questions"
)
EXPECTED_YEAR = 2014
DOI = "10.1177/0276146714527766"
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20575"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
SHARD_REL = Path("web/data/shards/social-sciences.json")

PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population",
]

checks = []


def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))


def find_shard():
    candidates = [Path.cwd() / SHARD_REL]
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidates.append(parent / SHARD_REL)
    for c in candidates:
        if c.exists():
            return c
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None, None
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it, shard
    return None, shard


def catalog_checks():
    rec, shard = load_record()
    check("catalog record exists", rec is not None,
          f"shard={shard}" if shard else "shard not found")
    if rec is None:
        return
    check("title matches", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("publication_year is 2014", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("status is open", rec.get("status") == "open", str(rec.get("status")))
    check("entry flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == EXPECTED_TIER, str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == EXPECTED_ADAPTER,
          str(ver.get("adapter")))
    check("verifier is pending (not implemented)", ver.get("verifier_repo") == EXPECTED_VERIFIER,
          str(ver.get("verifier_repo")))
    check("criteria text is the two-stage boilerplate",
          ver.get("criteria") == EXPECTED_CRITERIA, str(ver.get("criteria"))[:60])
    allowed_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    extra = set(ver.keys()) - allowed_keys
    check("verification object has zero pinning keys", not extra, f"extra={sorted(extra)}")
    statement = rec.get("statement") or ""
    check("statement is boilerplate (no pinned claim)",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    haystack = (statement + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in haystack]
    check("statement+criteria name no pinning terms", present == [], f"present={present}")
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("source DOI matches", src_url == f"https://doi.org/{DOI}", src_url)


def norm_title(t):
    return " ".join((t or "").strip().lower().split())


def http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = http_get_json(url).get("message", {})
        titles = msg.get("title") or []
        subtitles = msg.get("subtitle") or []
        # Crossref splits title and subtitle into separate fields; the full
        # title is title + ": " + subtitle. Compare both forms exactly.
        full_titles = list(titles)
        for t in titles:
            for s in subtitles:
                full_titles.append(f"{t}: {s}")
        title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in full_titles)
        years = []
        for key in ("published", "issued", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        if title_ok and EXPECTED_YEAR in years:
            confirmed += 1
            print(f"[PASS] Crossref CONFIRMED — exact title match "
                  f"(title+subtitle fields), years={years}")
        elif title_ok:
            skipped += 1
            print(f"[SKIP] Crossref title matches but year {EXPECTED_YEAR} not in {years}")
        else:
            failed += 1
            print(f"[FAIL] Crossref title mismatch: {titles}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] Crossref HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        failed += 1
        print(f"[FAIL] Crossref error: {e}")

    # OpenAlex
    url = "https://api.openalex.org/works/doi:" + DOI
    try:
        work = http_get_json(url)
        title_ok = norm_title(work.get("title")) == norm_title(EXPECTED_TITLE) or \
            norm_title(work.get("display_name")) == norm_title(EXPECTED_TITLE)
        year = work.get("publication_year")
        if title_ok and year == EXPECTED_YEAR:
            confirmed += 1
            print(f"[PASS] OpenAlex CONFIRMED — exact title match, year={year} ({work.get('id')})")
        elif title_ok:
            skipped += 1
            print(f"[SKIP] OpenAlex title matches but year={year}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex title mismatch: {work.get('title')}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        failed += 1
        print(f"[FAIL] OpenAlex error: {e}")

    check("live source check: >=1 provider confirms DOI identity",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def passes_two_stage(screening, lab, bar_screening, bar_lab):
    return screening >= bar_screening and lab >= bar_lab


def offline_checks():
    print("SYNTHETIC fixtures below are exact-fraction toy scores invented for "
          "this audit; they are not measurements from the source paper.")

    # Opposite verdicts under unstated pass bars.
    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = passes_two_stage(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = passes_two_stage(s, l, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          lenient is True)
    check("SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
          strict is False)

    # Controls: extreme scores agree under both bar sets.
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          passes_two_stage(*hi, Fraction(1, 2), Fraction(1, 2)) and
          passes_two_stage(*hi, Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not passes_two_stage(*lo, Fraction(1, 2), Fraction(1, 2)) and
          not passes_two_stage(*lo, Fraction(4, 5), Fraction(3, 4)))

    # Unresolved lab-vs-expert-review disjunction ("... or expert review").
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    bar = Fraction(1, 2)
    or_reading = screening >= bar and (lab >= bar or expert >= bar)
    lab_required = screening >= bar and lab >= bar
    check("SYNTHETIC expert-only submission passes the OR-reading", or_reading is True)
    check("SYNTHETIC expert-only submission fails the lab-required reading",
          lab_required is False)

    # Unspecified stage weighting flips the ranking of two submissions.
    X = (Fraction(9), Fraction(1))   # strong screening, weak lab
    Y = (Fraction(5), Fraction(5))   # balanced
    w1 = (Fraction(9), Fraction(1))  # screening-heavy
    w2 = (Fraction(1), Fraction(9))  # lab-heavy
    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]
    x1, y1 = weighted(X, w1), weighted(Y, w1)
    x2, y2 = weighted(X, w2), weighted(Y, w2)
    check("SYNTHETIC weighting (9,1): X=82 > Y=50", x1 == 82 and y1 == 50 and x1 > y1)
    check("SYNTHETIC weighting (1,9): X=18 < Y=50 (rank flip)", x2 == 18 and y2 == 50 and x2 < y2)


def main():
    offline = "--offline" in sys.argv
    catalog_checks()
    if offline:
        offline_checks()
    else:
        live_checks()
    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
