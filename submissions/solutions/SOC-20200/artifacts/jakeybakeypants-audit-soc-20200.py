#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20200 (Unsolved Science).

SOC-20200 is graded `tier3_hybrid_lab` with criteria demanding two-stage
validation (in-silico screening, then experimental lab confirmation OR
expert review), yet the catalog entry pins no hypothesis, metric, dataset,
threshold, pass bar, protocol, or stage weighting, and its verifier is
`verifiers/pending/soc-20200`. This artifact demonstrates the concrete
failure: under the entry as written, one and the same submission receives
opposite verdicts depending on unstated bars and on how the unresolved
lab-vs-expert-review disjunction is read.

Modes:
  live (default): verifies the source paper's identity (title + year) via
      Crossref and OpenAlex for DOI 10.1177/00076503221087701. Requires at
      least one provider to confirm; HTTP 429/404 count as SKIP, a genuine
      mismatch counts as FAIL.
  --offline: reads the catalog record from the repo shard and runs labeled
      SYNTHETIC exact-fraction fixtures proving the verdict flips. The
      fixtures are synthetic demonstrations of the spec gap, not data from
      the source paper.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/00076503221087701"
EXPECTED_TITLE = (
    "Standing on the Shoulders of Giants: Leveraging Management Research "
    "on Grand Challenges"
)
EXPECTED_YEAR = 2022
PROBLEM_ID = "SOC-20200"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return bool(ok)


def normalize_title(text):
    text = text.lower()
    for ch in ".,;:!?()[]{}'\"-–—/":
        text = text.replace(ch, " ")
    return " ".join(text.split())


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_years(msg):
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        val = msg.get(key) or {}
        parts = val.get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    return years


def live_check():
    confirmed = skipped = failed = 0

    # --- Crossref ---
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        years = crossref_years(msg)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("Crossref identity", True, f"exact title match, years {years}")
        else:
            failed += 1
            check("Crossref identity", False, f"title_ok={title_ok} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref identity — HTTP {e.code}")
        else:
            failed += 1
            check("Crossref identity", False, f"HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref identity — {type(e).__name__}: {e}")

    # --- OpenAlex ---
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
        year = data.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        wid = (data.get("id") or "").rsplit("/", 1)[-1]
        if title_ok and year_ok:
            confirmed += 1
            check("OpenAlex identity", True, f"{wid} exact title match, year {year}")
        else:
            failed += 1
            check("OpenAlex identity", False, f"title_ok={title_ok} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex identity — HTTP {e.code}")
        else:
            failed += 1
            check("OpenAlex identity", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex identity — {type(e).__name__}: {e}")

    print(f"source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms", confirmed >= 1, f"confirmed={confirmed}")
    check("no provider contradicts", failed == 0, f"failed={failed}")
    return confirmed, skipped, failed


def load_record():
    # artifact lives at submissions/solutions/SOC-20200/artifacts/
    here = Path(__file__).resolve()
    repo_root = here.parents[4]
    shard = repo_root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population",
]


def verdict_two_stage(screening, lab, bars):
    """Literal tier3 reading: both stages must clear their bar."""
    return screening >= bars[0] and lab >= bars[1]


def offline_checks():
    rec = load_record()
    if not check("catalog record found", rec is not None, PROBLEM_ID):
        return
    check("record id", rec.get("id") == PROBLEM_ID, rec.get("id", ""))
    check("record status open", rec.get("status") == "open", rec.get("status", ""))
    check("record title", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("record year", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", ver.get("tier", ""))
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", ver.get("adapter", ""))
    check("verifier still pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20200",
          ver.get("verifier_repo", ""))
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))
    known_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    extra = set(ver.keys()) - known_keys
    check("verification object has zero pinning keys", not extra, f"extra={sorted(extra)}")
    text = (rec.get("statement") or "") + " " + (ver.get("criteria") or "")
    present = [t for t in PINNING_TERMS if t in text.lower()]
    check("statement+criteria name no pinning terms", not present, f"present={present}")
    srcs = rec.get("sources") or [{}]
    check("source DOI matches", DOI in (srcs[0].get("url") or ""), srcs[0].get("url", ""))

    print("\n--- SYNTHETIC fixtures (labeled synthetic; not source-paper data) ---")

    # 1) Same submission, opposite verdicts under unstated bars.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          verdict_two_stage(screening, lab, lenient))
    check("SYNTHETIC same scores fail strict bars (4/5, 3/4)",
          not verdict_two_stage(screening, lab, strict))
    # Controls: the flip is not an artifact of always-pass/always-fail.
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          verdict_two_stage(Fraction(9, 10), Fraction(9, 10), lenient)
          and verdict_two_stage(Fraction(9, 10), Fraction(9, 10), strict))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not verdict_two_stage(Fraction(0), Fraction(0), lenient)
          and not verdict_two_stage(Fraction(0), Fraction(0), strict))

    # 2) Unresolved disjunction: "lab confirmation OR expert review".
    s2, lab2, expert2 = Fraction(1), Fraction(0), Fraction(1)
    or_reading = (s2 >= lenient[0]) and (lab2 >= lenient[1] or expert2 >= lenient[1])
    lab_required = (s2 >= lenient[0]) and (lab2 >= lenient[1])
    check("SYNTHETIC expert-only submission passes OR-reading", or_reading)
    check("SYNTHETIC same submission fails lab-required reading", not lab_required)

    # 3) Unspecified stage weighting flips rankings.
    def weighted(scores, weights):
        return (scores[0] * weights[0] + scores[1] * weights[1]) / (weights[0] + weights[1])

    x, y = (Fraction(9), Fraction(1)), (Fraction(5), Fraction(5))
    check("SYNTHETIC rank flip: X>Y under weights (9,1) [82/100 > 50/100]",
          weighted(x, (9, 1)) > weighted(y, (9, 1)),
          f"X={weighted(x, (9, 1))} Y={weighted(y, (9, 1))}")
    check("SYNTHETIC rank flip: X<Y under weights (1,9) [18/100 < 50/100]",
          weighted(x, (1, 9)) < weighted(y, (1, 9)),
          f"X={weighted(x, (1, 9))} Y={weighted(y, (1, 9))}")

    # 4) Target-blindness: with no pinned claim/metric, the criteria cannot
    # distinguish two different claims carrying identical stage scores.
    def verdict_for_claim(claim, s, l):
        return verdict_two_stage(s, l, lenient)  # claim never consulted

    check("SYNTHETIC criteria are claim-blind (unrelated claims score identically)",
          verdict_for_claim("claim-A", screening, lab)
          == verdict_for_claim("unrelated-claim-B", screening, lab))


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_checks()
    else:
        live_check()
    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
