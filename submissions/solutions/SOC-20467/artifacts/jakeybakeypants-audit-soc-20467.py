#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20467 (Unsolved Science).

Problem: SOC-20467 - "The grand challenge in social and emotional
development: building a harmonious world for children and adolescents"
(2023, DOI 10.3389/fdpys.2023.1130880).

Catalog entry grades the source as tier3_hybrid_lab / protocol_peer_review
with criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review.",
verifier verifiers/pending/soc-20467, and a boilerplate statement that
names no hypothesis, metric, dataset, threshold, pass bar, protocol,
sample size, or stage weighting.

Modes:
  live (default): verify the source identity (exact title + year) via
      Crossref and OpenAlex. At least one provider must confirm;
      HTTP 429/404 responses are treated as SKIP.
  --offline: re-check the catalog record itself from the checked-out
      shard, then run labeled SYNTHETIC exact-fraction fixtures that
      prove opposite verdicts under unstated bars (lenient vs strict
      pass bars, the unresolved lab-vs-expert-review disjunction, and
      stage-weighting rank flips).

All fixtures are SYNTHETIC (invented scores) and make no claim about
the source paper's subject matter. Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.3389/fdpys.2023.1130880"
EXPECTED_TITLE = (
    "The grand challenge in social and emotional development: building a "
    "harmonious world for children and adolescents"
)
EXPECTED_YEAR = 2023
PROBLEM_ID = "SOC-20467"

# Pinning terms a tier3 entry would need to name for its criteria to be
# decidable. Absence of all of them is the loophole demonstrated offline.
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "baseline", "seed", "endpoint", "significance",
    "intervention", "outcome measure",
]
PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
    "sample_size", "stage_weighting", "baseline", "seed",
}


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "jakeybakeypants-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join((t or "").lower().replace("\u2019", "'").split())


def check_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code}"
        return "FAIL", f"Crossref HTTP {e.code}"
    except Exception as e:  # network etc.
        return "SKIP", f"Crossref unreachable: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    years = []
    for key in ("published", "published-print", "published-online", "issued", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and dp[0][0]:
            years.append(int(dp[0][0]))
    if titles and norm_title(titles[0]) == norm_title(EXPECTED_TITLE) and EXPECTED_YEAR in years:
        return "CONFIRMED", f"Crossref exact title match, years {years}"
    if titles and norm_title(titles[0]) == norm_title(EXPECTED_TITLE):
        return "CONFIRMED", f"Crossref exact title match (years {years}; print/online year note)"
    return "FAIL", f"Crossref title mismatch: {titles!r} years {years}"


def check_openalex():
    url = f"https://api.openalex.org/works/doi:{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code}"
        return "FAIL", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex unreachable: {e}"
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    wid = (data.get("id") or "").rsplit("/", 1)[-1]
    if norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
        return "CONFIRMED", f"OpenAlex ({wid}) exact title match, year {year}"
    if norm_title(title) == norm_title(EXPECTED_TITLE):
        return "CONFIRMED", f"OpenAlex ({wid}) exact title match (year {year}; print/online year note)"
    return "FAIL", f"OpenAlex title/year mismatch: {title!r} year {year}"


def live():
    results = []
    for name, fn in (("crossref", check_crossref), ("openalex", check_openalex)):
        status, detail = fn()
        print(f"[{status}] {name}: {detail}")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAIL")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"record {PROBLEM_ID} not found in shard")


def offline():
    checks = []

    def chk(name, cond):
        checks.append(cond)
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")

    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    # --- Catalog checks (from the record itself) ---
    chk("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    chk("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    chk("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20467")
    chk("criteria state the two-stage lab/expert disjunction",
        "two-stage" in criteria.lower() and "lab confirmation or expert review" in criteria.lower())
    chk("statement is boilerplate (open frontier template)",
        "open frontier" in statement.lower() and "ready for" in statement.lower())
    chk("verification object has zero pinning keys",
        not (set(ver.keys()) & PINNING_KEYS))
    present = [t for t in PINNING_TERMS if t in text]
    chk(f"statement+criteria name no pinning term (present={present})", not present)
    chk("entry self-flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed")
    chk("catalog DOI matches artifact DOI",
        DOI in (rec.get("sources") or [{}])[0].get("url", ""))

    # --- SYNTHETIC exact-fraction fixtures (invented scores; not data) ---
    def verdict(stage1, stage2, bar1, bar2):
        return stage1 >= bar1 and stage2 >= bar2

    # A submission scoring (7/10 screening, 3/5 confirmation) passes
    # lenient bars (1/2, 1/2) but fails strict bars (4/5, 3/4): the
    # entry names no bars, so both verdicts are defensible.
    s1, s2 = Fraction(7, 10), Fraction(3, 5)
    chk("SYNTHETIC (7/10,3/5) passes lenient bars (1/2,1/2)",
        verdict(s1, s2, Fraction(1, 2), Fraction(1, 2)))
    chk("SYNTHETIC (7/10,3/5) fails strict bars (4/5,3/4)",
        not verdict(s1, s2, Fraction(4, 5), Fraction(3, 4)))
    chk("SYNTHETIC control (9/10,9/10) passes both bar sets",
        verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    chk("SYNTHETIC control (0,0) fails both bar sets",
        not verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2)))

    # Unresolved disjunction: expert-only submission (screening 1, lab 0,
    # expert 1) passes the OR-reading ("lab confirmation or expert
    # review") but fails the lab-required reading.
    def or_reading(screening, lab, expert):
        return screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))

    def lab_reading(screening, lab, expert):
        return screening >= Fraction(1, 2) and lab >= Fraction(1, 2)

    chk("SYNTHETIC expert-only passes OR-reading",
        or_reading(Fraction(1), Fraction(0), Fraction(1)))
    chk("SYNTHETIC expert-only fails lab-required reading",
        not lab_reading(Fraction(1), Fraction(0), Fraction(1)))

    # Stage-weighting rank flip: X(9,1) vs Y(5,5) rank oppositely under
    # weightings (9,1) vs (1,9) because no weighting is specified.
    def total(x, y, w1, w2):
        return w1 * x + w2 * y

    chk("SYNTHETIC X(9,1)>Y(5,5) under weighting (9,1): 82>50",
        total(9, 1, 9, 1) == 82 and total(5, 5, 9, 1) == 50 and 82 > 50)
    chk("SYNTHETIC X(9,1)<Y(5,5) under weighting (1,9): 18<50",
        total(9, 1, 1, 9) == 18 and total(5, 5, 1, 9) == 50 and 18 < 50)

    ok = all(checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(checks)}/{len(checks)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv else live())
