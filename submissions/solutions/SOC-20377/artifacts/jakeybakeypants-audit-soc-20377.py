#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20377 (Unsolved Science).

Problem: SOC-20377 -- "GRAND CHALLENGE No. 5: COMMUNICATING ARCHAEOLOGY
Outreach and Narratives in Professional Practice" (2020, OpenAlex
W3084162150, no DOI).

Audit claim: the catalog entry grades this archaeology-outreach /
professional-practice article as tier3_hybrid_lab, whose criteria demand
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review." The entry's
statement is boilerplate and names no hypothesis, metric, dataset,
threshold, pass bar, or protocol; the verification object carries zero
pinning keys; the verifier is pending (verifiers/pending/soc-20377).
Consequently the same evidence can pass or fail depending on unstated
choices: the pass bar for each stage, whether the "lab confirmation OR
expert review" disjunction requires the lab stage at all, and how the two
stages are weighted.

Modes:
  live (default): verify the source identity (title + year) against
    OpenAlex (and Crossref if a DOI were present in the record; the
    record carries none, so Crossref is SKIP). Requires >=1 provider to
    confirm and 0 failures; HTTP 429/404 are treated as SKIP.
  --offline: re-read the catalog record from the shard and check the
    audit angle directly, then prove opposite verdicts with labeled
    SYNTHETIC exact-fraction fixtures. The fixtures are illustrative
    only; they make no claim about the source paper's subject matter.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20377"
EXPECTED_TITLE = (
    "GRAND CHALLENGE No. 5: COMMUNICATING ARCHAEOLOGY "
    "Outreach and Narratives in Professional Practice"
)
EXPECTED_YEAR = 2020
OPENALEX_ID = "W3084162150"
OPENALEX_URL = f"https://openalex.org/{OPENALEX_ID}"
OPENALEX_API = f"https://api.openalex.org/works/{OPENALEX_ID}"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)
PINNING_KEYS_ALLOWED = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
PINNING_TERMS = [
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass bar",
    "protocol",
    "sample size",
    "assay",
    "control group",
    "effect size",
    "tolerance",
    "weighting",
    "baseline",
    "seed",
    "p-value",
    "confidence interval",
    "statistical significance",
]
USER_AGENT = "muse-unsolved-science-audit (mailto:jakemba7@gmail.com)"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {label}"
    if detail:
        line += f" -- {detail}"
    print(line)
    if not ok:
        FAILURES.append(label)
    return ok


def fetch_json(url):
    """Return (data, skip_reason). skip_reason set on 429/404/transport error."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp), None
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            return None, f"HTTP {exc.code}"
        return None, f"HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return None, f"transport error: {exc}"


def norm_title(title):
    return re.sub(r"\s+", " ", (title or "").strip().lower())


def live_check():
    print("== LIVE SOURCE CHECK ==")
    confirmed = 0
    failed = 0
    skipped = 0

    data, skip = fetch_json(
        OPENALEX_API + "?select=id,title,publication_year,doi,cited_by_count,type"
    )
    if skip:
        skipped += 1
        print(f"[SKIP] OpenAlex {OPENALEX_ID}: {skip}")
    else:
        title_ok = norm_title(data.get("title")) == norm_title(EXPECTED_TITLE)
        year_ok = data.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(
                f"[CONFIRMED] OpenAlex {OPENALEX_ID}: exact title match, "
                f"year {data.get('publication_year')}, "
                f"cited_by_count {data.get('cited_by_count')}, "
                f"doi {data.get('doi')}"
            )
        else:
            failed += 1
            print(
                f"[FAILED] OpenAlex {OPENALEX_ID}: title={data.get('title')!r} "
                f"year={data.get('publication_year')!r}"
            )

    # The catalog record carries no DOI (OpenAlex-only source), so the
    # Crossref check is not applicable; treat as SKIP per audit spec.
    skipped += 1
    print("[SKIP] Crossref: catalog record carries no DOI (OpenAlex-only source)")

    ok = confirmed >= 1 and failed == 0
    check(
        "live identity confirmed by >=1 provider with 0 failures",
        ok,
        f"confirmed={confirmed}, skipped={skipped}, failed={failed}",
    )
    return ok


def load_record():
    shard = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def offline_check():
    print("== OFFLINE CATALOG CHECKS ==")
    rec = load_record()
    if rec is None:
        check(f"record {PROBLEM_ID} present in shard", False)
        return False

    check("record id", rec.get("id") == PROBLEM_ID, str(rec.get("id")))
    check("record title", rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    check("publication_year", rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))

    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20377",
        str(ver.get("verifier_repo")),
    )
    check("criteria text", ver.get("criteria") == EXPECTED_CRITERIA, str(ver.get("criteria")))
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) == PINNING_KEYS_ALLOWED,
        f"keys={sorted(ver.keys())}",
    )

    statement = rec.get("statement") or ""
    check(
        "statement is boilerplate",
        statement.startswith("Peer-reviewed open frontier"),
        statement[:80],
    )

    text = (statement + " " + (ver.get("criteria") or "")).lower()
    found = []
    for term in PINNING_TERMS:
        if re.search(r"\b" + re.escape(term) + r"\b", text):
            found.append(term)
    check(
        "statement+criteria name no pinning term",
        not found,
        f"found={found}" if found else "none of hypothesis/metric/dataset/threshold/pass bar/protocol/...",
    )

    sources = rec.get("sources") or []
    src_url = (sources[0].get("url") if sources else None)
    check("source URL is the OpenAlex work", src_url == OPENALEX_URL, str(src_url))
    check(
        "entry flags community audit needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )

    print("== SYNTHETIC FIXTURES (labeled synthetic; exact fractions) ==")

    def two_stage_verdict(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    check(
        "SYNTHETIC candidate (7/10, 3/5) passes lenient bars (1/2, 1/2)",
        two_stage_verdict(cand, lenient) is True,
    )
    check(
        "SYNTHETIC candidate (7/10, 3/5) fails strict bars (4/5, 3/4) -> opposite verdict",
        two_stage_verdict(cand, strict) is False,
    )

    strong = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage_verdict(strong, lenient) and two_stage_verdict(strong, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage_verdict(zero, lenient) and not two_stage_verdict(zero, strict))

    # Disjunction flip: screening=1, lab=0, expert=1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check(
        "SYNTHETIC expert-only submission passes OR-reading of 'lab or expert review'",
        or_reading is True,
    )
    check(
        "SYNTHETIC expert-only submission fails lab-required reading -> opposite verdict",
        lab_required is False,
    )

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(scores, weights):
        return sum(s * w for s, w in zip(scores, weights))

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w_screen = (Fraction(9), Fraction(1))
    w_confirm = (Fraction(1), Fraction(9))
    check(
        "SYNTHETIC weighting (9,1): X=82 > Y=50",
        weighted(x, w_screen) == 82 and weighted(y, w_screen) == 50,
    )
    check(
        "SYNTHETIC weighting (1,9): X=18 < Y=50 -> rank flips",
        weighted(x, w_confirm) == 18 and weighted(y, w_confirm) == 50,
    )

    return not FAILURES


def main():
    if "--offline" in sys.argv[1:]:
        ok = offline_check()
    else:
        ok = live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
