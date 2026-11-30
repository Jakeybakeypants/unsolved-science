#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20385.

Catalog problem SOC-20385: "GRAND CHALLENGE No. 3: DIGITAL ARCHAEOLOGY
Technology-Enabled Learning in Archaeology" (2020; OpenAlex W3083786991,
no DOI).

The catalog entry grades this education/pedagogy paper as
tier3_hybrid_lab with criteria "Two-stage validation: reproducible
in-silico / analytical screening followed by experimental lab
confirmation or expert review.", while its statement is boilerplate
("Peer-reviewed open frontier ...") and its verifier is pending
(verifiers/pending/soc-20385). This artifact demonstrates that the
entry's acceptance criteria are not decidable as written:

  * Live mode (default): verifies the source identity against the
    OpenAlex API (title + publication year). The catalog record has no
    DOI, so no Crossref check applies. Requires >= 1 provider to
    confirm; HTTP 429/404 responses are treated as SKIP.

  * Offline mode (--offline): re-reads the catalog record from
    web/data/shards/social-sciences.json and checks that (a) the tier /
    criteria / verifier are as described, (b) the verification object
    has zero pinning keys, and (c) statement + criteria name no
    hypothesis / metric / dataset / threshold / pass bar / protocol.
    It then runs labeled SYNTHETIC exact-fraction fixtures showing
    that one and the same submission receives opposite verdicts under
    different unstated pass bars, that the "lab confirmation or expert
    review" disjunction admits an expert-only submission that a
    lab-required reading rejects, and that the ranking of two
    submissions flips with the unstated stage weighting. The fixtures
    are synthetic by construction and make no claim about the source
    paper's subject matter.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; prints "OVERALL: FAIL" and exits 1 otherwise.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20385"
OPENALEX_ID = "W3083786991"
EXPECTED_TITLE = (
    "GRAND CHALLENGE No. 3: DIGITAL ARCHAEOLOGY "
    "Technology-Enabled Learning in Archaeology"
)
EXPECTED_YEAR = 2020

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
    "stage weighting",
    "weighting",
    "seed",
    "baseline",
    "null hypothesis",
    "p-value",
    "significance",
    "randomized",
    "replication",
]

PINNING_KEYS = {
    "hypothesis",
    "metric",
    "dataset",
    "threshold",
    "pass_bar",
    "protocol",
    "sample_size",
    "assay",
    "control_group",
    "effect_size",
    "tolerance",
    "stage_weighting",
    "weighting",
    "seed",
    "baseline",
    "null_hypothesis",
    "significance",
}


def load_catalog_record():
    """Find and return the SOC-20385 record from the catalog shard."""
    here = Path(__file__).resolve()
    candidates = [
        Path.cwd() / "web" / "data" / "shards" / "social-sciences.json",
        here.parents[4] / "web" / "data" / "shards" / "social-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text())
            items = (
                data
                if isinstance(data, list)
                else data.get("problems", data.get("items", []))
            )
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item, path
    return None, None


def catalog_checks(record):
    """Check the catalog entry's shape. Returns (checks, failures)."""
    checks = []
    failures = []

    def check(name, ok, detail=""):
        checks.append((name, ok, detail))
        if not ok:
            failures.append(name)

    ver = record.get("verification") or {}
    statement = record.get("statement") or ""
    criteria = ver.get("criteria") or ""

    check(
        "catalog tier is tier3_hybrid_lab",
        ver.get("tier") == "tier3_hybrid_lab",
        str(ver.get("tier")),
    )
    check(
        "catalog adapter is protocol_peer_review",
        ver.get("adapter") == "protocol_peer_review",
        str(ver.get("adapter")),
    )
    check(
        "verifier is pending",
        ver.get("verifier_repo") == "verifiers/pending/soc-20385",
        str(ver.get("verifier_repo")),
    )
    check(
        "criteria demand two-stage validation with lab/expert disjunction",
        "two-stage validation" in criteria.lower()
        and "lab confirmation or expert review" in criteria.lower(),
        criteria,
    )
    check(
        "statement is boilerplate (no problem-specific content)",
        statement.startswith("Peer-reviewed open frontier"),
        statement,
    )
    check(
        "verification object has zero pinning keys",
        not (set(ver.keys()) & PINNING_KEYS),
        "keys=" + ",".join(sorted(ver.keys())),
    )
    text = (statement + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in text]
    check(
        "statement+criteria name no pinning term",
        not found,
        "found=" + ",".join(found),
    )
    check(
        "catalog itself flags spec_audit needed",
        record.get("spec_audit") == "community_audit_needed",
        str(record.get("spec_audit")),
    )
    check(
        "catalog source is the OpenAlex work (no DOI)",
        any(
            OPENALEX_ID in (s.get("url") or "")
            for s in record.get("sources", [])
        )
        and all("doi.org" not in (s.get("url") or "") for s in record.get("sources", [])),
        str(record.get("sources")),
    )
    return checks, failures


def synthetic_fixtures():
    """Labeled SYNTHETIC exact-fraction fixtures.

    These fixtures are synthetic by construction: they model the
    entry's two-stage criteria abstractly (stage scores vs. unstated
    pass bars) and demonstrate that the criteria as written do not
    determine a unique verdict. They make no claim about the source
    paper's subject matter.
    """
    checks = []
    failures = []

    def check(name, ok, detail=""):
        checks.append((name, ok, detail))
        if not ok:
            failures.append(name)

    def passes_both_stages(scores, bars):
        return scores[0] >= bars[0] and scores[1] >= bars[1]

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    # One and the same submission, opposite verdicts under unstated bars.
    submission = (Fraction(7, 10), Fraction(3, 5))
    check(
        "SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
        passes_both_stages(submission, lenient),
    )
    check(
        "SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4)",
        not passes_both_stages(submission, strict),
    )

    # Controls: extreme submissions get consistent verdicts.
    strong = (Fraction(9, 10), Fraction(9, 10))
    empty = (Fraction(0), Fraction(0))
    check(
        "SYNTHETIC control (9/10, 9/10) passes both bar sets",
        passes_both_stages(strong, lenient) and passes_both_stages(strong, strict),
    )
    check(
        "SYNTHETIC control (0, 0) fails both bar sets",
        not passes_both_stages(empty, lenient)
        and not passes_both_stages(empty, strict),
    )

    # The "lab confirmation or expert review" disjunction: an expert-only
    # submission passes the OR-reading but fails a lab-required reading.
    def or_reading(screening, lab, expert):
        return screening >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))

    def lab_required_reading(screening, lab, expert):
        return screening >= Fraction(1, 2) and lab >= Fraction(1, 2)

    expert_only = (Fraction(1), Fraction(0), Fraction(1))
    check(
        "SYNTHETIC expert-only submission (screening 1, lab 0, expert 1) "
        "passes OR-reading",
        or_reading(*expert_only),
    )
    check(
        "SYNTHETIC expert-only submission fails lab-required reading",
        not lab_required_reading(*expert_only),
    )

    # Stage-weighting rank flip: X(9,1) vs Y(5,5) under weights (9,1)
    # and (1,9) gives 82 > 50 but 18 < 50.
    def weighted(scores, weights):
        return scores[0] * weights[0] + scores[1] * weights[1]

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w_screening_heavy = (Fraction(9), Fraction(1))
    w_lab_heavy = (Fraction(1), Fraction(9))
    check(
        "SYNTHETIC rank flip: X(9,1) > Y(5,5) under weights (9,1) (82 > 50)",
        weighted(x, w_screening_heavy) == 82
        and weighted(y, w_screening_heavy) == 50
        and weighted(x, w_screening_heavy) > weighted(y, w_screening_heavy),
    )
    check(
        "SYNTHETIC rank flip: X(9,1) < Y(5,5) under weights (1,9) (18 < 50)",
        weighted(x, w_lab_heavy) == 18
        and weighted(y, w_lab_heavy) == 50
        and weighted(x, w_lab_heavy) < weighted(y, w_lab_heavy),
    )
    return checks, failures


def live_openalex_check():
    """Verify the source identity via the OpenAlex API.

    Returns one of: ("CONFIRMED", detail), ("FAILED", detail),
    ("SKIPPED", detail). HTTP 429/404 are treated as SKIPPED.
    """
    url = "https://api.openalex.org/works/" + OPENALEX_ID
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIPPED", f"HTTP {e.code}"
        return "FAILED", f"HTTP {e.code}"
    except Exception as e:  # network errors etc.
        return "SKIPPED", repr(e)
    title = (data.get("title") or "").strip()
    year = data.get("publication_year")
    if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
        return "CONFIRMED", f"title match, year {year}, cited_by {data.get('cited_by_count')}"
    return "FAILED", f"title={title!r} year={year!r}"


def main(argv):
    offline = "--offline" in argv
    all_failures = []

    record, shard_path = load_catalog_record()
    if record is None:
        print("FAIL: could not locate SOC-20385 in catalog shard")
        print("OVERALL: FAIL")
        return 1
    print(f"Catalog record loaded from {shard_path}")

    checks, failures = catalog_checks(record)
    for name, ok, detail in checks:
        print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" [{detail}]" if detail and not ok else ""))
    all_failures.extend(failures)

    if offline:
        checks, failures = synthetic_fixtures()
        for name, ok, detail in checks:
            print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" [{detail}]" if detail and not ok else ""))
        all_failures.extend(failures)
    else:
        status, detail = live_openalex_check()
        print(f"OpenAlex {OPENALEX_ID}: {status} ({detail})")
        # The catalog record carries no DOI, so Crossref does not apply.
        confirmed = 1 if status == "CONFIRMED" else 0
        failed = 1 if status == "FAILED" else 0
        skipped = 1 if status == "SKIPPED" else 0
        print(f"Live source check: confirmed={confirmed} failed={failed} skipped={skipped}")
        if confirmed < 1:
            all_failures.append("live source check: no provider confirmed identity")

    if all_failures:
        print("Failures: " + "; ".join(all_failures))
        print("OVERALL: FAIL")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
