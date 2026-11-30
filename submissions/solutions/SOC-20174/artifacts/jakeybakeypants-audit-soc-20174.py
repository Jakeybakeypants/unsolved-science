#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20174 (Unsolved Science).

SOC-20174 is "Transformational Business Models, Grand Challenges, and
Social Impact" (Ignasi Marti, Journal of Business Ethics, 2018;
DOI 10.1007/s10551-018-3824-3). The catalog grades this conceptual
business-ethics article as tier3_hybrid_lab / protocol_peer_review with
criteria "Two-stage validation: reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review",
while pinning no hypothesis, population, metric, dataset, sample size,
effect threshold, screening pass bar, stage-2 pass bar, or experimental
protocol, and the verifier is still verifiers/pending/soc-20174.

Two modes:

  Live (default): verify the source identity against Crossref and
  OpenAlex (title + publication year). HTTP 429 or a network failure
  for one provider is treated as SKIP; at least one provider must
  confirm for an overall PASS.

  --offline: verify, against the checked-out catalog shard, that the
  entry really is graded tier3_hybrid_lab with the boilerplate
  statement, a pending verifier, zero pinning keys in the verification
  object, and zero pinning terms in statement+criteria; then run
  labeled SYNTHETIC fixtures with exact Fraction arithmetic proving
  that the criteria as written give opposite verdicts for identical
  evidence (unpinned pass bars, and the "lab confirmation or expert
  review" disjunction).

All fixtures are SYNTHETIC: they model the *criteria text*, not any
business, firm, or social-impact claim. No claim about business models
or social impact is made anywhere in this artifact.

Python 3.12 standard library only.
"""

from __future__ import annotations

import json
import pathlib
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction

PROBLEM_ID = "SOC-20174"
DOI = "10.1007/s10551-018-3824-3"
EXPECTED_TITLE = "Transformational Business Models, Grand Challenges, and Social Impact"
EXPECTED_YEAR = 2018
SHARD_REL = "web/data/shards/social-sciences.json"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

# Keys that would pin a gradeable two-stage claim if present in the
# verification object. The audit asserts none of them is present.
PINNING_KEYS = [
    "hypothesis", "claim", "population", "intervention", "metric",
    "dataset", "data_source", "sample_size", "n", "effect_size",
    "threshold", "pass_bar", "screening_bar", "stage1_bar", "stage2_bar",
    "protocol", "assay", "instrument", "outcome", "baseline", "tolerance",
]

# Terms that would pin a testable claim if they appeared in the entry's
# statement or criteria (word-boundary, case-insensitive).
PINNING_TERMS = [
    "hypothesis", "metric", "dataset", "sample size", "threshold",
    "effect size", "p-value", "confidence interval", "population",
    "intervention", "outcome measure", "assay", "cohort", "survey",
    "regression", "baseline", "pass bar", "accuracy", "firms",
    "numeric", "protocol steps", "randomized", "control group",
]

RESULTS: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, ok, detail))
    mark = "PASS" if ok else "FAIL"
    print(f"[{mark}] {name}" + (f" -- {detail}" if detail else ""))


def normalize_title(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def fetch_json(url: str) -> dict | None:
    """Return parsed JSON, or None on 429/network/parse failure (SKIP)."""
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(f"  provider SKIP ({type(exc).__name__}: {exc}) for {url}")
        return None


def live_checks() -> None:
    confirmed = 0
    # --- Crossref ---
    cr = fetch_json(f"https://api.crossref.org/works/{urllib.request.quote(DOI, safe='')}")
    if cr is not None:
        msg = cr.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        parts = (msg.get("published") or msg.get("published-online") or {}).get("date-parts") or [[None]]
        year = parts[0][0] if parts and parts[0] else None
        record("Crossref title matches catalog title", title_ok, f"got {titles!r}")
        record("Crossref year is 2018", year == EXPECTED_YEAR, f"got {year!r}")
        if title_ok and year == EXPECTED_YEAR:
            confirmed += 1
    # --- OpenAlex ---
    oa = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if oa is not None:
        title_ok = normalize_title(oa.get("display_name") or "") == normalize_title(EXPECTED_TITLE)
        year = oa.get("publication_year")
        record("OpenAlex title matches catalog title", title_ok, f"got {oa.get('display_name')!r} ({oa.get('id')})")
        record("OpenAlex year is 2018", year == EXPECTED_YEAR, f"got {year!r}")
        if title_ok and year == EXPECTED_YEAR:
            confirmed += 1
    record("at least one provider confirms source identity", confirmed >= 1, f"{confirmed} provider(s) confirmed")


def find_shard() -> pathlib.Path | None:
    here = pathlib.Path(__file__).resolve()
    candidates = [pathlib.Path.cwd() / SHARD_REL]
    # artifact lives at submissions/solutions/<ID>/artifacts/<file>.py
    candidates.append(here.parent.parent.parent.parent / SHARD_REL)
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def offline_checks() -> None:
    shard = find_shard()
    record("catalog shard located", shard is not None, str(shard))
    if shard is None:
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    record("SOC-20174 entry exists in shard", entry is not None)
    if entry is None:
        return

    record("catalog title matches source title", entry.get("title") == EXPECTED_TITLE, repr(entry.get("title")))
    record("catalog status is open", entry.get("status") == "open", repr(entry.get("status")))
    record("catalog year is 2018", entry.get("publication_year") == EXPECTED_YEAR, repr(entry.get("publication_year")))

    ver = entry.get("verification") or {}
    record("graded tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", repr(ver.get("tier")))
    record("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", repr(ver.get("adapter")))
    record("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/soc-20174", repr(ver.get("verifier_repo")))
    record("criteria is the two-stage lab text", ver.get("criteria") == EXPECTED_CRITERIA, repr(ver.get("criteria")))

    statement = entry.get("statement") or ""
    record("statement is boilerplate", "Peer-reviewed open frontier" in statement, statement[:80])

    present_keys = [k for k in PINNING_KEYS if k in ver]
    record("zero pinning keys in verification object", not present_keys,
           f"keys present: {sorted(ver.keys())}; pinning keys found: {present_keys}")

    text = f"{statement} {ver.get('criteria', '')}"
    found_terms = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text, re.IGNORECASE)]
    record("zero pinning terms in statement+criteria", not found_terms, f"found: {found_terms}")

    synthetic_fixtures()


def two_stage_verdict(screening: Fraction, lab: Fraction | None, expert_accept: bool,
                      bar1: Fraction, bar2: Fraction, lab_required: bool) -> bool:
    """Model the criteria text as a two-stage gate.

    Stage 1: screening score must reach bar1. Stage 2: either the lab
    score must reach bar2, or (under the OR-reading of "lab confirmation
    or expert review") an expert-review accept suffices with no lab run.
    The criteria pin neither bar1, bar2, nor which reading applies.
    """
    if screening < bar1:
        return False
    if lab_required:
        return lab is not None and lab >= bar2
    return (lab is not None and lab >= bar2) or expert_accept


def synthetic_fixtures() -> None:
    print("  -- SYNTHETIC fixtures (model the criteria text only; no business/social-impact claim) --")
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))

    # Fixture 1: identical evidence, opposite verdicts from unpinned bars.
    s_screen, s_lab = Fraction(7, 10), Fraction(3, 5)
    v_lenient = two_stage_verdict(s_screen, s_lab, False, *lenient, lab_required=True)
    v_strict = two_stage_verdict(s_screen, s_lab, False, *strict, lab_required=True)
    record("SYNTHETIC fixture 1: same scores pass lenient bars, fail strict bars",
           v_lenient is True and v_strict is False,
           f"screening=7/10 lab=3/5; lenient(1/2,1/2)={v_lenient}, strict(4/5,3/4)={v_strict}")

    # Fixture 2: expert-review-only submission (no lab run at all) flips
    # on the unpinned "or expert review" disjunction.
    e_screen = Fraction(9, 10)
    v_or = two_stage_verdict(e_screen, None, True, *lenient, lab_required=False)
    v_lab = two_stage_verdict(e_screen, None, True, *lenient, lab_required=True)
    record("SYNTHETIC fixture 2: expert-only passes OR-reading, fails lab-required reading",
           v_or is True and v_lab is False,
           f"screening=9/10, no lab run, expert accept; OR-reading={v_or}, lab-required={v_lab}")

    # Control A: zero evidence fails under every reading/bar combination.
    z_all = all(
        not two_stage_verdict(Fraction(0), Fraction(0), False, *bars, lab_required=lr)
        for bars in (lenient, strict) for lr in (True, False)
    )
    record("SYNTHETIC control: zero scores fail under all readings", z_all)

    # Control B: perfect evidence passes under every reading/bar combination.
    p_all = all(
        two_stage_verdict(Fraction(1), Fraction(1), False, *bars, lab_required=lr)
        for bars in (lenient, strict) for lr in (True, False)
    )
    record("SYNTHETIC control: perfect scores pass under all readings", p_all)


def main(argv: list[str]) -> int:
    if "--offline" in argv:
        print(f"Offline exact test for {PROBLEM_ID} (catalog shard + synthetic fixtures)")
        offline_checks()
    else:
        print(f"Live source check for {PROBLEM_ID} (DOI {DOI})")
        live_checks()
    ok = all(passed for _, passed, _ in RESULTS)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
