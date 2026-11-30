#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20363.

SOC-20363 is the catalog entry for "New grand challenge for multimedia
information retrieval: bridging the utility gap" (2012,
DOI 10.1007/s13735-012-0019-z). The catalog grades it tier3_hybrid_lab
(protocol_peer_review) with criteria: "Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab confirmation
or expert review." The verifier is verifiers/pending/soc-20363.

This artifact demonstrates that the entry as specified is not decidable:
it names no testable claim, metric, dataset, pass bar, protocol, or stage
weighting, so the same submission receives opposite verdicts under
different unstated choices.

Modes:
  (default)  Live source check: verify the DOI's title and year against
             Crossref and OpenAlex (>=1 provider must confirm; HTTP
             429/404 are treated as SKIP), plus the offline catalog
             checks and synthetic fixtures.
  --offline  Catalog checks + synthetic fixtures only (no network).

All fixtures are SYNTHETIC and labeled as such. They illustrate the
specification gap; they make no claim about the paper's subject matter.
Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20363"
DOI = "10.1007/s13735-012-0019-z"
EXPECTED_TITLE = (
    "New grand challenge for multimedia information retrieval: "
    "bridging the utility gap"
)
EXPECTED_YEAR = 2012
SHARD_REL = Path("web/data/shards/social-sciences.json")

results = []  # list of (status, label); status in PASS / FAIL / SKIP


def record(status, label):
    results.append((status, label))
    print(f"[{status}] {label}")


def normalize_title(t):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", t.lower())).strip()


# ---------------------------------------------------------------------------
# Catalog checks (offline; read the shard from the repo root)
# ---------------------------------------------------------------------------

PINNING_KEYS = [
    "hypothesis", "metric", "dataset", "threshold", "pass_bar", "passbar",
    "protocol", "sample_size", "assay", "control_group", "effect_size",
    "tolerance", "stage_weighting", "weights", "seed", "baseline",
]

PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "threshold", "pass bar", "protocol",
    "sample size", "assay", "control group", "effect size", "tolerance",
    "stage weighting", "seed", "baseline", "test set", "training set",
]


def load_record():
    repo_root = Path(__file__).resolve().parents[4]
    shard_path = repo_root / SHARD_REL
    data = json.loads(shard_path.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", [])
    )
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if rec is None:
        record("FAIL", f"catalog record {PROBLEM_ID} not found in shard")
        return
    record("PASS", f"catalog record {PROBLEM_ID} found in social-sciences shard")

    record(
        "PASS" if rec.get("title") == EXPECTED_TITLE else "FAIL",
        f"title matches source: {rec.get('title')!r}",
    )
    record(
        "PASS" if rec.get("publication_year") == EXPECTED_YEAR else "FAIL",
        f"publication_year == {EXPECTED_YEAR}",
    )

    ver = rec.get("verification") or {}
    record(
        "PASS" if ver.get("tier") == "tier3_hybrid_lab" else "FAIL",
        "tier is tier3_hybrid_lab (lab confirmation demanded)",
    )
    record(
        "PASS" if ver.get("adapter") == "protocol_peer_review" else "FAIL",
        "adapter is protocol_peer_review",
    )
    record(
        "PASS" if ver.get("verifier_repo") == "verifiers/pending/soc-20363" else "FAIL",
        "verifier is pending: verifiers/pending/soc-20363",
    )

    criteria = ver.get("criteria", "")
    record(
        "PASS" if "Two-stage validation" in criteria else "FAIL",
        "criteria demand two-stage validation",
    )
    record(
        "PASS" if "or expert review" in criteria else "FAIL",
        "criteria contain unresolved disjunction 'lab confirmation or expert review'",
    )

    statement = rec.get("statement", "")
    record(
        "PASS" if statement.startswith("Peer-reviewed open frontier") else "FAIL",
        "statement is boilerplate ('Peer-reviewed open frontier ...')",
    )

    extra_keys = [k for k in ver if k in PINNING_KEYS]
    record(
        "PASS" if not extra_keys else "FAIL",
        f"verification object has zero pinning keys (found: {extra_keys})",
    )

    text = (statement + " " + criteria).lower()
    named = [
        t for t in PINNING_TERMS
        if re.search(r"\b" + re.escape(t) + r"\b", text)
    ]
    record(
        "PASS" if not named else "FAIL",
        f"statement+criteria name no pinning term (found: {named})",
    )

    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    record(
        "PASS" if src_url == f"https://doi.org/{DOI}" else "FAIL",
        f"source URL is the DOI: {src_url}",
    )


# ---------------------------------------------------------------------------
# Synthetic fixtures (exact fractions; labeled SYNTHETIC)
# ---------------------------------------------------------------------------

def two_stage_pass(scores, bars):
    return scores[0] >= bars[0] and scores[1] >= bars[1]


def synthetic_fixtures():
    print("-- SYNTHETIC fixtures (illustrate the spec gap only) --")

    # (1) Same stage scores, opposite verdicts under unstated pass bars.
    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    record(
        "PASS" if two_stage_pass(scores, lenient) else "FAIL",
        f"SYNTHETIC scores {scores} pass lenient bars {lenient}",
    )
    record(
        "PASS" if not two_stage_pass(scores, strict) else "FAIL",
        f"SYNTHETIC scores {scores} fail strict bars {strict} (opposite verdict)",
    )

    # (2) Controls behave under both bar choices.
    strong = (Fraction(9, 10), Fraction(9, 10))
    record(
        "PASS" if two_stage_pass(strong, lenient) and two_stage_pass(strong, strict) else "FAIL",
        "SYNTHETIC control (9/10, 9/10) passes both bar choices",
    )
    zero = (Fraction(0), Fraction(0))
    record(
        "PASS" if not two_stage_pass(zero, lenient) and not two_stage_pass(zero, strict) else "FAIL",
        "SYNTHETIC control (0, 0) fails both bar choices",
    )

    # (3) The 'lab confirmation or expert review' disjunction flips verdicts.
    lab_score = Fraction(0)       # no lab confirmation at all
    expert_score = Fraction(1)    # perfect expert review
    bar = Fraction(1, 2)
    or_reading = (lab_score >= bar) or (expert_score >= bar)
    lab_required = lab_score >= bar
    record(
        "PASS" if or_reading else "FAIL",
        "SYNTHETIC expert-only submission passes the OR reading of the disjunction",
    )
    record(
        "PASS" if not lab_required else "FAIL",
        "SYNTHETIC expert-only submission fails the lab-required reading (opposite verdict)",
    )

    # (4) Unspecified stage weighting flips the ranking of two submissions.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(s, w):
        return w[0] * s[0] + w[1] * s[1]

    w_stage1 = (Fraction(9, 10), Fraction(1, 10))
    w_stage2 = (Fraction(1, 10), Fraction(9, 10))
    record(
        "PASS" if weighted(x, w_stage1) > weighted(y, w_stage1) else "FAIL",
        f"SYNTHETIC stage-1-heavy weighting: X={weighted(x, w_stage1)} > Y={weighted(y, w_stage1)}",
    )
    record(
        "PASS" if weighted(x, w_stage2) < weighted(y, w_stage2) else "FAIL",
        f"SYNTHETIC stage-2-heavy weighting: X={weighted(x, w_stage2)} < Y={weighted(y, w_stage2)} (rank flip)",
    )


# ---------------------------------------------------------------------------
# Live source check (Crossref + OpenAlex)
# ---------------------------------------------------------------------------

def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0 "
            "(mailto:jakeybakeypants@users.noreply.github.com)"
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:  # network failure -> SKIP, not a verdict
        return f"error:{e}", None


def year_ok(years):
    # Accept the catalog year, tolerating print-vs-online off-by-one.
    return any(abs(y - EXPECTED_YEAR) <= 1 for y in years)


def live_checks():
    confirmed = 0
    failed = 0

    status, cr = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status in (429, 404) or cr is None:
        record("SKIP", f"Crossref lookup skipped (status={status})")
    else:
        msg = cr.get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                years.append(parts[0][0])
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        if title_ok and year_ok(years):
            confirmed += 1
            record("PASS", f"Crossref confirms title+year (years={years})")
        else:
            failed += 1
            record("FAIL", f"Crossref mismatch: title={titles!r} years={years}")

    status, oa = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
    if status in (429, 404) or oa is None:
        record("SKIP", f"OpenAlex lookup skipped (status={status})")
    else:
        title_ok = normalize_title(oa.get("title") or "") == normalize_title(EXPECTED_TITLE)
        years = [oa.get("publication_year")] if oa.get("publication_year") else []
        if title_ok and year_ok(years):
            confirmed += 1
            record("PASS", f"OpenAlex confirms title+year ({oa.get('id')}, year={years})")
        else:
            failed += 1
            record("FAIL", f"OpenAlex mismatch: title={oa.get('title')!r} years={years}")

    return confirmed, failed


# ---------------------------------------------------------------------------

def main():
    offline = "--offline" in sys.argv[1:]
    catalog_checks()
    synthetic_fixtures()

    confirmed = failed = 0
    if not offline:
        confirmed, failed = live_checks()

    any_fail = any(s == "FAIL" for s, _ in results)
    if any_fail:
        print("OVERALL: FAIL")
        return 1
    if not offline and confirmed < 1:
        print(f"OVERALL: FAIL (confirmed={confirmed}, failed={failed}: no provider confirmed)")
        return 1
    if offline:
        print("OVERALL: PASS")
    else:
        print(f"OVERALL: PASS (confirmed={confirmed}, failed={failed})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
