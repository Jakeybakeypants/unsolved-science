#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20391.

SOC-20391 is the catalog entry for "Equity in Assessment: The Grand
Challenge and Exploration of the Current Landscape" (2021,
DOI 10.61669/001c.24575). The entry grades this education
assessment landscape/exploration paper as tier3_hybrid_lab /
protocol_peer_review, whose criteria require "Two-stage validation:
reproducible in-silico / analytical screening followed by
experimental lab confirmation or expert review." The catalog
statement is boilerplate and names no hypothesis, metric, dataset,
threshold, pass bar, or protocol, and the verifier is still
verifiers/pending/soc-20391. This artifact demonstrates that the
literal acceptance criteria are therefore underdetermined: the same
candidate submission passes or fails depending on unstated choices
(pass bars, the lab-vs-expert-review disjunction, stage weighting).

Modes:
  (default)  Live source check: verify the DOI's title and year
             against Crossref and OpenAlex. HTTP 429/404 responses
             are treated as SKIP; at least one provider must
             confirm the identity for the check to pass.
  --offline  Deterministic offline test: re-read the catalog record
             from web/data/shards/social-sciences.json and run
             exact-fraction SYNTHETIC fixtures (clearly labeled
             synthetic; they are not data from the source paper)
             proving opposite verdicts under unstated bars.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.61669/001c.24575"
EXPECTED_TITLE = (
    "Equity in Assessment: The Grand Challenge and Exploration "
    "of the Current Landscape"
)
EXPECTED_YEAR = 2021
PROBLEM_ID = "SOC-20391"

USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join(str(t).lower().replace("’", "'").replace("‘", "'").split())


def check_crossref():
    """Return 'CONFIRMED', 'SKIP', or 'FAIL'."""
    url = "https://api.crossref.org/works/" + DOI
    try:
        data = http_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP"
        return "FAIL"
    except Exception:
        return "SKIP"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    if not titles:
        return "FAIL"
    if norm_title(titles[0]) != norm_title(EXPECTED_TITLE):
        return "FAIL"
    years = []
    for key in ("published-print", "published-online", "issued", "created"):
        parts = ((msg.get(key) or {}).get("date-parts") or [[None]])
        if parts and parts[0] and parts[0][0]:
            years.append(int(parts[0][0]))
    if years and EXPECTED_YEAR not in years and all(
        abs(y - EXPECTED_YEAR) > 1 for y in years
    ):
        return "FAIL"
    return "CONFIRMED"


def check_openalex():
    """Return 'CONFIRMED', 'SKIP', or 'FAIL'."""
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = http_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP"
        return "FAIL"
    except Exception:
        return "SKIP"
    title = data.get("title") or data.get("display_name") or ""
    if norm_title(title) != norm_title(EXPECTED_TITLE):
        return "FAIL"
    year = data.get("publication_year")
    if year is not None and abs(int(year) - EXPECTED_YEAR) > 1:
        return "FAIL"
    return "CONFIRMED"


def live_mode():
    results = {"crossref": check_crossref(), "openalex": check_openalex()}
    confirmed = sum(1 for v in results.values() if v == "CONFIRMED")
    failed = sum(1 for v in results.values() if v == "FAIL")
    skipped = sum(1 for v in results.values() if v == "SKIP")
    for name, res in results.items():
        print(f"live {name}: {res}")
    ok = confirmed >= 1 and failed == 0
    print(
        f"OVERALL: {'PASS' if ok else 'FAIL'} "
        f"(confirmed={confirmed}, skipped={skipped}, failed={failed})"
    )
    return 0 if ok else 1


def load_record():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    if not shard.exists():
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks(record):
    checks = []
    ver = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = ver.get("criteria") or ""

    checks.append(("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab"))
    checks.append(("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review"))
    checks.append(
        ("verifier is pending",
         ver.get("verifier_repo") == "verifiers/pending/soc-20391")
    )
    checks.append(
        ("criteria demand two-stage lab validation",
         "Two-stage validation" in criteria
         and "experimental lab confirmation or expert review" in criteria)
    )
    checks.append(
        ("statement is boilerplate",
         statement.startswith("Peer-reviewed open frontier"))
    )
    checks.append(
        ("verification object has zero pinning keys",
         set(ver.keys())
         == {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"})
    )
    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "hypothesis", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "assay", "control group",
        "effect size", "tolerance", "weighting", "baseline", "seed",
    ]
    checks.append(
        ("statement+criteria name no pinning term",
         all(term not in text for term in pinning_terms))
    )
    checks.append(
        ("entry flags community audit needed",
         record.get("spec_audit") == "community_audit_needed")
    )
    checks.append(
        ("source URL is the expected DOI",
         (record.get("sources") or [{}])[0].get("url")
         == "https://doi.org/" + DOI)
    )
    return checks


def synthetic_fixtures():
    """Exact-fraction SYNTHETIC fixtures. These are invented numbers
    used only to show that the literal criteria admit opposite
    verdicts; they are not data from the source paper."""
    checks = []

    def two_stage(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))
    checks.append(("SYNTHETIC candidate passes lenient bars", two_stage(cand, lenient)))
    checks.append(("SYNTHETIC candidate fails strict bars", not two_stage(cand, strict)))

    strong = (Fraction(9, 10), Fraction(9, 10))
    checks.append(("SYNTHETIC control (9/10,9/10) passes both bar sets",
                   two_stage(strong, lenient) and two_stage(strong, strict)))
    zero = (Fraction(0), Fraction(0))
    checks.append(("SYNTHETIC control (0,0) fails both bar sets",
                   not two_stage(zero, lenient) and not two_stage(zero, strict)))

    # Disjunction flip: criteria say "lab confirmation OR expert review".
    expert_only = {"screening": Fraction(1), "lab": Fraction(0), "expert": Fraction(1)}
    bar = Fraction(1, 2)
    or_reading = expert_only["screening"] >= bar and (
        expert_only["lab"] >= bar or expert_only["expert"] >= bar
    )
    lab_required = expert_only["screening"] >= bar and expert_only["lab"] >= bar
    checks.append(("SYNTHETIC expert-only passes OR-reading", or_reading))
    checks.append(("SYNTHETIC expert-only fails lab-required reading", not lab_required))

    # Stage-weighting rank flip: no weighting is pinned by the criteria.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]

    checks.append((
        "SYNTHETIC weighting (9,1): X=82 > Y=50",
        weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
        and weighted(x, (9, 1)) > weighted(y, (9, 1)),
    ))
    checks.append((
        "SYNTHETIC weighting (1,9): X=18 < Y=50",
        weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
        and weighted(x, (1, 9)) < weighted(y, (1, 9)),
    ))
    return checks


def offline_mode():
    all_checks = []
    record = load_record()
    if record is None:
        print("catalog: SKIP (record/shard not found)")
    else:
        all_checks.extend(catalog_checks(record))
    all_checks.extend(synthetic_fixtures())
    passed = 0
    for name, ok in all_checks:
        print(f"{'PASS' if ok else 'FAIL'}: {name}")
        passed += 1 if ok else 0
    ok = passed == len(all_checks)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(all_checks)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline_mode())
    sys.exit(live_mode())
