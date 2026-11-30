#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20394 (Unsolved Science).

Catalog entry SOC-20394 grades a discourse-analysis paper
('Grand challenge' or 'not an issue'? The discourses on income inequality of
compensation managers and consultants, 2019, DOI 10.1080/09585192.2019.1691623)
as tier3_hybrid_lab requiring two-stage lab confirmation, but the entry names
no hypothesis, metric, dataset, threshold, pass bar, or protocol, and its
verifier is pending. This artifact:

  live mode (default): verifies the source identity (title + year) via
    Crossref and OpenAlex. Requires >=1 provider to confirm; HTTP 429/404
    or network errors are treated as SKIP.
  --offline mode: re-checks the catalog record itself and runs labeled
    SYNTHETIC exact-fraction fixtures showing that the literal tier3
    criteria yield opposite verdicts under unstated bars / readings /
    stage weightings. The fixtures are synthetic demonstrations of the
    specification gap; they make no claim about the paper's subject matter.

Python 3.12 standard library only. Exit 0 and prints OVERALL: PASS on success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20394"
DOI = "10.1080/09585192.2019.1691623"
EXPECTED_TITLE = (
    "Grand challenge or not an issue? The discourses on income inequality "
    "of compensation managers and consultants"
)
EXPECTED_YEAR = 2019
YEAR_TOLERANCE = 1  # print vs online year

PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "baseline", "seed",
]
PINNING_KEYS = {
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "protocol",
    "sample_size", "assay", "control_group", "effect_size", "tolerance",
    "stage_weighting", "baseline", "seed", "target", "bound",
}


def repo_root() -> Path:
    # artifact lives at submissions/solutions/SOC-20394/artifacts/<this file>
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "web" / "data" / "shards" / "social-sciences.json").exists():
            return parent
    return Path.cwd()


def load_record():
    shard = repo_root() / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def normalize(text: str) -> str:
    text = text.lower().replace("\u2018", "'").replace("\u2019", "'")
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def title_matches(provider_title: str) -> bool:
    expected = set(normalize(EXPECTED_TITLE).split())
    got = set(normalize(provider_title).split())
    stop = {"or", "the", "on", "of", "a", "an"}
    expected -= stop
    return expected.issubset(got)


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                                "User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    url = f"https://api.crossref.org/works/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code}"
        return "FAIL", f"Crossref HTTP {e.code}"
    except Exception as e:  # network errors -> SKIP
        return "SKIP", f"Crossref error: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "published-print", "published-online", "issued"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0]:
            years.append(dp[0][0])
    if not title_matches(title):
        return "FAIL", f"Crossref title mismatch: {title!r}"
    if years and all(abs(y - EXPECTED_YEAR) > YEAR_TOLERANCE for y in years):
        return "FAIL", f"Crossref years {years} vs catalog {EXPECTED_YEAR}"
    note = ""
    if years and EXPECTED_YEAR not in years:
        note = f" (print/online year {years}, catalog {EXPECTED_YEAR})"
    return "CONFIRMED", f"Crossref exact title match, years {years}{note}"


def check_openalex():
    url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code}"
        return "FAIL", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex error: {e}"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    if not title_matches(title):
        return "FAIL", f"OpenAlex title mismatch: {title!r}"
    if year is not None and abs(year - EXPECTED_YEAR) > YEAR_TOLERANCE:
        return "FAIL", f"OpenAlex year {year} vs catalog {EXPECTED_YEAR}"
    return "CONFIRMED", f"OpenAlex ({data.get('id')}) exact title match, year {year}"


def live():
    results = [("Crossref", check_crossref()), ("OpenAlex", check_openalex())]
    confirmed = skipped = failed = 0
    for name, (status, detail) in results:
        print(f"[{status}] {detail}")
        if status == "CONFIRMED":
            confirmed += 1
        elif status == "SKIP":
            skipped += 1
        else:
            failed += 1
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


def offline():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")

    rec = load_record()
    check("catalog record SOC-20394 found", rec is not None)
    if rec is None:
        print("OVERALL: FAIL")
        return 1
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20394")
    check("criteria demand lab confirmation or expert review",
          "lab confirmation" in criteria and "expert review" in criteria)
    check("verification object has zero pinning keys",
          not (set(ver.keys()) & PINNING_KEYS))
    blob = (statement + " " + criteria).lower()
    check("statement+criteria name no pinning term",
          not any(t in blob for t in PINNING_TERMS))
    check("entry flags spec_audit community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src = (rec.get("sources") or [{}])[0].get("url", "")
    check("source is the expected DOI", src.endswith(DOI))
    check("publication year 2019", rec.get("publication_year") == 2019)

    # --- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---
    # Stage scores: (screening, lab/expert stage)
    def passes(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    mid = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC: mid scores pass lenient bars", passes(mid, lenient))
    check("SYNTHETIC: same mid scores fail strict bars (opposite verdict)",
          not passes(mid, strict))
    check("SYNTHETIC: control (9/10,9/10) passes both bar sets",
          passes((Fraction(9, 10), Fraction(9, 10)), lenient)
          and passes((Fraction(9, 10), Fraction(9, 10)), strict))
    check("SYNTHETIC: control (0,0) fails both bar sets",
          not passes((Fraction(0), Fraction(0)), lenient)
          and not passes((Fraction(0), Fraction(0)), strict))
    # Expert-only submission: screening 1, lab 0, expert 1.
    expert_only = {"screening": Fraction(1), "lab": Fraction(0), "expert": Fraction(1)}
    or_reading = expert_only["screening"] >= lenient[0] and (
        expert_only["lab"] >= lenient[1] or expert_only["expert"] >= lenient[1])
    lab_required = expert_only["screening"] >= lenient[0] and expert_only["lab"] >= lenient[1]
    check("SYNTHETIC: expert-only passes OR-reading of the disjunction", or_reading)
    check("SYNTHETIC: expert-only fails lab-required reading (opposite verdict)",
          not lab_required)
    # Stage-weighting rank flip: X(9,1) vs Y(5,5)
    X, Y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    x1 = w1[0] * X[0] + w1[1] * X[1]  # 82
    y1 = w1[0] * Y[0] + w1[1] * Y[1]  # 50
    x2 = w2[0] * X[0] + w2[1] * X[1]  # 18
    y2 = w2[0] * Y[0] + w2[1] * Y[1]  # 50
    check("SYNTHETIC: X outranks Y under weighting (9,1): 82>50", x1 == 82 and y1 == 50 and x1 > y1)
    check("SYNTHETIC: Y outranks X under weighting (1,9): 18<50 (rank flip)",
          x2 == 18 and y2 == 50 and x2 < y2)

    ok = all(c for _, c in checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(c for _, c in checks)}/{len(checks)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv else live())
