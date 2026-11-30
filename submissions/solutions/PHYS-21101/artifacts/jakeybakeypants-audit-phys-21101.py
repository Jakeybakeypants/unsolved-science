#!/usr/bin/env python3
"""Spec audit artifact for PHYS-21101.

Catalog entry: "Nonaqueous Lithium-Oxygen batteries: Reaction mechanism and
critical open questions" (2020, DOI 10.1016/j.ensm.2020.03.007), graded
tier3_hybrid_lab / protocol_peer_review with verifier
verifiers/pending/phys-21101.

Audit claim: the catalog entry pins no hypothesis, metric, dataset,
threshold, pass bar, protocol, or stage weighting for its two-stage lab
criteria, so the literal criteria admit opposite verdicts under unstated
bars. This script checks that claim against the catalog record itself
(--offline) and verifies the source identity live via Crossref/OpenAlex.

The numeric fixtures in --offline mode are SYNTHETIC exact-fraction
fixtures: they demonstrate that the criteria text, taken literally, does
not determine a verdict. They are not measurements of any real battery,
model, or experiment, and this audit makes no claim about the source
paper's subject matter.

Python 3.12 standard library only.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.ensm.2020.03.007"
EXPECTED_TITLE = "Nonaqueous Lithium–Oxygen batteries: Reaction mechanism and critical open questions"
EXPECTED_YEAR = 2020
PROBLEM_ID = "PHYS-21101"

CHECKS = []  # (name, ok)


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    print(f"{'PASS' if ok else 'FAIL'}: {name}")


# ---------------------------------------------------------------- live mode

def _get_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakemba7@gmail.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _norm_title(t):
    return " ".join((t or "").replace("–", "-").replace("—", "-").split()).lower()


def live_crossref():
    """Return 'CONFIRMED', 'SKIP', or 'FAILED'."""
    try:
        data = _get_json(f"https://api.crossref.org/works/{DOI}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP"
        return "FAILED"
    except Exception:
        return "FAILED"
    msg = data.get("message") or {}
    titles = msg.get("title") or []
    years = []
    for key in ("published", "published-online", "published-print", "issued", "created"):
        node = msg.get(key) or {}
        parts = node.get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    title_ok = bool(titles) and _norm_title(titles[0]) == _norm_title(EXPECTED_TITLE)
    year_ok = EXPECTED_YEAR in years
    print(f"  crossref: title_match={title_ok} years={years}")
    return "CONFIRMED" if (title_ok and year_ok) else "FAILED"


def live_openalex():
    """Return 'CONFIRMED', 'SKIP', or 'FAILED'."""
    try:
        data = _get_json(f"https://api.openalex.org/works/doi:{DOI}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP"
        return "FAILED"
    except Exception:
        return "FAILED"
    title_ok = _norm_title(data.get("title")) == _norm_title(EXPECTED_TITLE)
    year_ok = data.get("publication_year") == EXPECTED_YEAR
    print(f"  openalex: id={data.get('id')} title_match={title_ok} year={data.get('publication_year')}")
    return "CONFIRMED" if (title_ok and year_ok) else "FAILED"


def run_live():
    results = []
    for name, fn in (("Crossref", live_crossref), ("OpenAlex", live_openalex)):
        r = fn()
        results.append(r)
        print(f"{name}: {r}")
    confirmed = results.count("CONFIRMED")
    skipped = results.count("SKIP")
    failed = results.count("FAILED")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live source identity confirmed by >=1 provider", confirmed >= 1)
    check("no provider contradicted source identity", failed == 0)


# -------------------------------------------------------------- offline mode

def load_catalog_record():
    here = Path(__file__).resolve()
    # artifacts/<this>.py -> PHYS-21101 -> solutions -> submissions -> repo root
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in catalog shard")


PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "weighting", "baseline", "seed",
    "endpoint", "significance", "intervention", "outcome measure",
    "measurement", "population", "cathode", "anode", "electrolyte",
    "capacity", "cycle", "overpotential", "voltage", "efficiency",
]

SUBJECT_TERMS = [
    "lithium", "oxygen", "batter", "reaction mechanism", "open question",
]


def run_offline():
    rec = load_catalog_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    combined = (statement + " " + criteria).lower()

    check("catalog id is PHYS-21101", rec.get("id") == "PHYS-21101")
    check("catalog title matches source title", rec.get("title") == EXPECTED_TITLE)
    check("catalog publication_year is 2020", rec.get("publication_year") == 2020)
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-21101")
    check(
        "criteria are the boilerplate two-stage text",
        criteria == "Two-stage validation: reproducible in-silico / analytical screening "
        "followed by experimental lab confirmation or expert review.",
    )
    check(
        "statement is boilerplate with no problem-specific content",
        statement.startswith("Peer-reviewed open frontier (2020, 172 citations)"),
    )
    check(
        "verification object has zero pinning keys",
        set(ver.keys()) == {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"},
    )
    present = [t for t in PINNING_TERMS if t in combined]
    check(f"statement+criteria name no pinning term (present={present})", not present)
    subject_present = [t for t in SUBJECT_TERMS if t in combined]
    check(f"statement+criteria name no subject term (present={subject_present})", not subject_present)
    check("entry flags spec_audit community_audit_needed", rec.get("spec_audit") == "community_audit_needed")

    # ---- SYNTHETIC exact-fraction fixtures (not measurements) ----
    # Two-stage reading: stage1 (screening) and stage2 (lab confirmation)
    # scores vs pass bars. The criteria text pins no bars, so the same
    # scores flip verdicts under lenient vs strict unstated bars.
    def two_stage(s1, s2, bar1, bar2):
        return s1 >= bar1 and s2 >= bar2

    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    cand = (Fraction(7, 10), Fraction(3, 5))  # SYNTHETIC
    check(
        "SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
        two_stage(*cand, *lenient) is True,
    )
    check(
        "SYNTHETIC stage scores (7/10, 3/5) fail strict bars (4/5, 3/4) -> opposite verdicts",
        two_stage(*cand, *strict) is False,
    )
    check(
        "SYNTHETIC control (9/10, 9/10) passes both bar sets",
        two_stage(Fraction(9, 10), Fraction(9, 10), *lenient)
        and two_stage(Fraction(9, 10), Fraction(9, 10), *strict),
    )
    check(
        "SYNTHETIC control (0, 0) fails both bar sets",
        not two_stage(Fraction(0), Fraction(0), *lenient)
        and not two_stage(Fraction(0), Fraction(0), *strict),
    )

    # The criteria's "or expert review" disjunction: an expert-only
    # submission passes under the OR-reading but fails under a
    # lab-confirmation-required reading. The text resolves neither.
    expert_only = {"screening": Fraction(1), "lab": Fraction(0), "expert": Fraction(1)}  # SYNTHETIC
    or_reading = expert_only["screening"] >= Fraction(1, 2) and (
        expert_only["lab"] >= Fraction(1, 2) or expert_only["expert"] >= Fraction(1, 2)
    )
    lab_reading = expert_only["screening"] >= Fraction(1, 2) and expert_only["lab"] >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes the OR-reading", or_reading is True)
    check("SYNTHETIC expert-only submission fails lab-required reading -> opposite verdicts", lab_reading is False)

    # Unstated stage weighting flips the ranking of two candidates.
    x = (Fraction(9, 10), Fraction(1, 10))  # SYNTHETIC candidate X
    y = (Fraction(1, 2), Fraction(1, 2))    # SYNTHETIC candidate Y

    def weighted(scores, weights):
        return (scores[0] * weights[0] + scores[1] * weights[1]) / (weights[0] + weights[1])

    w_a = (Fraction(9), Fraction(1))  # screening-heavy
    w_b = (Fraction(1), Fraction(9))  # lab-heavy
    check(
        "SYNTHETIC weighting (9,1): X (41/50) outranks Y (1/2)",
        weighted(x, w_a) == Fraction(41, 50) and weighted(x, w_a) > weighted(y, w_a),
    )
    check(
        "SYNTHETIC weighting (1,9): X (9/50) ranks below Y (1/2) -> rank flip",
        weighted(x, w_b) == Fraction(9, 50) and weighted(x, w_b) < weighted(y, w_b),
    )


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        run_offline()
    else:
        run_live()
    passed = sum(1 for _, ok in CHECKS if ok)
    total = len(CHECKS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
