#!/usr/bin/env python3.12
"""Spec-audit artifact for HUM-20135.

Problem: HUM-20135 -- "The Refutation and Vindication of 'Open Question'
Argument: Trend in Contemporary Western Meta-ethics" (2011, OpenAlex
W908779719, no DOI).

Catalog grading under audit:
  tier          = tier3_hybrid_lab
  adapter       = protocol_peer_review
  verifier_repo = verifiers/pending/hum-20135
  criteria      = "Two-stage validation: reproducible in-silico / analytical
                   screening followed by experimental lab confirmation or
                   expert review."

The source is a meta-ethics philosophy paper about Moore's open question
argument. The catalog statement is boilerplate and names no hypothesis,
metric, dataset, protocol, threshold, or assay, so the two-stage lab
criteria cannot decide any concrete submission: the same scores pass or
fail depending on unstated pass bars, the lab-vs-expert-review disjunction,
and unspecified stage weighting.

Modes:
  (default)  live OpenAlex source check + offline exact tests
  --offline  offline exact tests only (deterministic, stdlib only)

All numeric fixtures below are SYNTHETIC and labeled as such. They use
exact fractions and make no claim about meta-ethics, the open question
argument, or the paper's contents.

Exit code 0 iff OVERALL: PASS.
"""

from __future__ import annotations

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "HUM-20135"
OPENALEX_ID = "W908779719"
EXPECTED_YEAR = 2011
EXPECTED_TITLE = (
    "The Refutation and Vindication of \"Open Question\" Argument:"
    "Trend in Contemporary Western Meta-ethics"
)

# Words that would pin a testable two-stage lab benchmark if present in the
# catalog statement/criteria. None of them appear (checked below).
PINNING_TERMS = [
    "hypothesis",
    "dataset",
    "metric",
    "assay",
    "threshold",
    "protocol",
    "sample size",
    "control group",
    "effect size",
    "p-value",
    "replication",
]

# Keys that would pin the verification if present in the verification object.
PINNING_KEYS = [
    "hypothesis",
    "dataset",
    "metric",
    "threshold",
    "protocol",
    "assay",
    "pass_bar",
    "baseline",
]

RESULTS: list[tuple[str, str, str]] = []  # (status, name, detail)


def record(status: str, name: str, detail: str = "") -> None:
    RESULTS.append((status, name, detail))
    suffix = f" -- {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")


def normalize_title(t: str) -> str:
    return re.sub(r"\s+", " ", t.replace("\u201c", '"').replace("\u201d", '"')).strip().lower()


def find_catalog_entry() -> dict | None:
    """Locate the HUM-20135 entry in the arts-humanities shard, if present."""
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "arts-humanities.json"
        if shard.is_file():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", [])
            )
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
            return None
    return None


def catalog_checks() -> None:
    entry = find_catalog_entry()
    if entry is None:
        record("SKIP", "catalog entry lookup", "shard not found next to artifact")
        return
    v = entry.get("verification") or {}
    record(
        "PASS" if entry.get("title") == EXPECTED_TITLE else "FAIL",
        "catalog title matches expected",
        repr(entry.get("title")),
    )
    record(
        "PASS" if entry.get("status") == "open" else "FAIL",
        "catalog status is open",
        repr(entry.get("status")),
    )
    record(
        "PASS" if entry.get("publication_year") == EXPECTED_YEAR else "FAIL",
        "catalog publication_year is 2011",
        repr(entry.get("publication_year")),
    )
    record(
        "PASS" if v.get("tier") == "tier3_hybrid_lab" else "FAIL",
        "catalog tier is tier3_hybrid_lab",
        repr(v.get("tier")),
    )
    record(
        "PASS" if v.get("adapter") == "protocol_peer_review" else "FAIL",
        "catalog adapter is protocol_peer_review",
        repr(v.get("adapter")),
    )
    record(
        "PASS" if v.get("verifier_repo") == "verifiers/pending/hum-20135" else "FAIL",
        "verifier is pending (not implemented)",
        repr(v.get("verifier_repo")),
    )
    criteria = v.get("criteria", "")
    record(
        "PASS" if "experimental lab confirmation" in criteria else "FAIL",
        "criteria demand experimental lab confirmation",
    )
    statement = entry.get("statement", "")
    record(
        "PASS" if statement.startswith("Peer-reviewed open frontier") else "FAIL",
        "statement is boilerplate (no problem-specific content)",
        statement[:60] + "...",
    )
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    record(
        "PASS" if not present else "FAIL",
        "statement+criteria name no pinning terms",
        f"present={present}" if present else "none of " + ",".join(PINNING_TERMS),
    )
    keys_present = [k for k in PINNING_KEYS if k in v]
    record(
        "PASS" if not keys_present else "FAIL",
        "verification object has no pinning keys",
        f"present={keys_present}" if keys_present else "keys=" + ",".join(sorted(v)),
    )
    src = (entry.get("sources") or [{}])[0].get("url", "")
    record(
        "PASS" if src == f"https://openalex.org/{OPENALEX_ID}" else "FAIL",
        "catalog source is the OpenAlex work (no DOI)",
        src,
    )


def live_check() -> None:
    url = f"https://api.openalex.org/works/{OPENALEX_ID}"
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            d = json.load(resp)
    except Exception as exc:  # network unavailable: skip, do not fail offline tests
        record("SKIP", "OpenAlex live fetch", f"{type(exc).__name__}: {exc}")
        return
    title = d.get("title") or d.get("display_name") or ""
    record(
        "PASS" if normalize_title(title) == normalize_title(EXPECTED_TITLE) else "FAIL",
        "OpenAlex title matches catalog title",
        repr(title),
    )
    record(
        "PASS" if d.get("publication_year") == EXPECTED_YEAR else "FAIL",
        "OpenAlex publication_year is 2011",
        repr(d.get("publication_year")),
    )
    record(
        "PASS" if d.get("type") == "article" else "FAIL",
        "OpenAlex type is article",
        repr(d.get("type")),
    )
    record(
        "PASS" if not d.get("doi") else "FAIL",
        "OpenAlex record has no DOI (OpenAlex is the source of record)",
        repr(d.get("doi")),
    )


def two_stage_verdict(screen: Fraction, lab: Fraction,
                      bar_screen: Fraction, bar_lab: Fraction) -> bool:
    return screen >= bar_screen and lab >= bar_lab


def synthetic_fixtures() -> None:
    print("-- SYNTHETIC fixtures (exact fractions; no claim about the paper) --")

    # Fixture 1: same two-stage scores, opposite verdicts under unstated bars.
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(screen, lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(screen, lab, Fraction(4, 5), Fraction(3, 4))
    record(
        "PASS" if (lenient and not strict) else "FAIL",
        "SYNTHETIC fixture 1: scores (7/10, 3/5) pass lenient bars (1/2, 1/2) "
        "but fail strict bars (4/5, 3/4)",
        f"lenient={lenient} strict={strict}",
    )
    hi = (Fraction(9, 10), Fraction(9, 10))
    lo = (Fraction(0), Fraction(0))
    record(
        "PASS"
        if (
            two_stage_verdict(*hi, Fraction(1, 2), Fraction(1, 2))
            and two_stage_verdict(*hi, Fraction(4, 5), Fraction(3, 4))
            and not two_stage_verdict(*lo, Fraction(1, 2), Fraction(1, 2))
            and not two_stage_verdict(*lo, Fraction(4, 5), Fraction(3, 4))
        )
        else "FAIL",
        "SYNTHETIC fixture 1 controls: (9/10, 9/10) passes both bar sets, "
        "(0, 0) fails both",
    )

    # Fixture 2: the "lab confirmation OR expert review" disjunction.
    # Submission with expert endorsement but no lab result.
    lab_score, expert = Fraction(0), Fraction(1)
    or_reading = lab_score >= Fraction(1, 2) or expert >= Fraction(1, 2)
    lab_required = lab_score >= Fraction(1, 2)
    record(
        "PASS" if (or_reading and not lab_required) else "FAIL",
        "SYNTHETIC fixture 2: expert-only submission (lab 0, expert 1) passes "
        "OR-reading, fails lab-required reading",
        f"or_reading={or_reading} lab_required={lab_required}",
    )

    # Fixture 3: unspecified stage weighting flips the ranking.
    x = (9, 1)  # (screening, lab)
    y = (5, 5)

    def weighted(pair: tuple[int, int], w: tuple[int, int]) -> int:
        return pair[0] * w[0] + pair[1] * w[1]

    screen_heavy = weighted(x, (9, 1)) > weighted(y, (9, 1))  # 82 > 50
    lab_heavy = weighted(x, (1, 9)) > weighted(y, (1, 9))      # 18 < 50
    record(
        "PASS" if (screen_heavy and not lab_heavy) else "FAIL",
        "SYNTHETIC fixture 3: X(9,1) beats Y(5,5) under weights (9,1) "
        "(82>50) but loses under weights (1,9) (18<50)",
        f"screen_heavy_X_wins={screen_heavy} lab_heavy_X_wins={lab_heavy}",
    )


def main() -> int:
    offline_only = "--offline" in sys.argv[1:]
    print(f"HUM-20135 spec-audit artifact (mode={'offline' if offline_only else 'live+offline'})")
    catalog_checks()
    if not offline_only:
        live_check()
    synthetic_fixtures()
    failed = [r for r in RESULTS if r[0] == "FAIL"]
    overall = "FAIL" if failed else "PASS"
    print(f"OVERALL: {overall}")
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
