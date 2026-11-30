#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20582 (Unsolved Science).

Entry under audit: SOC-20582 — "The role of attention bias to threat in
anxiety: mechanisms, modulators and open questions" (2017,
DOI 10.1016/j.cobeha.2017.09.008), graded tier3_hybrid_lab /
protocol_peer_review with a pending verifier.

Live mode (default): verifies the source identity (title + year) via
Crossref and OpenAlex. At least one provider must CONFIRM; HTTP 429/404
and network errors are treated as SKIP, never as confirmation.

Offline mode (--offline): checks the catalog record itself (tier,
criteria, pending verifier, absence of pinning terms/keys) and then runs
labeled SYNTHETIC exact-fraction fixtures demonstrating that identical
stage scores receive opposite verdicts under different unstated pass
bars, that an expert-only submission flips with the reading of "or",
and that rankings flip across unstated stage weightings. The fixtures
are arithmetic demonstrations only; they make no claim about the
paper's subject matter.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0
on success; exits 1 on failure.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.cobeha.2017.09.008"
EXPECTED_TITLE = (
    "The role of attention bias to threat in anxiety: mechanisms, "
    "modulators and open questions"
)
EXPECTED_YEAR = 2017
PROBLEM_ID = "SOC-20582"

checks_run = 0
checks_passed = 0


def check(name, ok, detail=""):
    global checks_run, checks_passed
    checks_run += 1
    if ok:
        checks_passed += 1
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (stdlib urllib)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join(str(t).lower().replace(":", " ").split())


def crossref_check():
    """Return 'CONFIRMED', 'SKIP', or 'FAILED'."""
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            return "SKIP", f"HTTP {e.code}"
        return "FAILED", f"HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"{type(e).__name__}: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title_ok = any(norm_title(t) == norm_title(EXPECTED_TITLE) for t in titles)
    years = []
    for key in ("published", "published-print", "published-online", "issued"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
    detail = f"titles={titles!r} years={years}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAILED", detail


def openalex_check():
    """Return 'CONFIRMED', 'SKIP', or 'FAILED'."""
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            return "SKIP", f"HTTP {e.code}"
        return "FAILED", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"{type(e).__name__}: {e}"
    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    wid = data.get("id", "")
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year_ok = isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1
    detail = f"{wid} title={title!r} year={year}"
    if title_ok and year_ok:
        return "CONFIRMED", detail
    return "FAILED", detail


def live_mode():
    print(f"Live source check for DOI {DOI}")
    confirmed = skipped = failed = 0
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        result, detail = fn()
        print(f"  {name}: {result} — {detail}")
        if result == "CONFIRMED":
            confirmed += 1
        elif result == "SKIP":
            skipped += 1
        else:
            failed += 1
    print(f"  confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms title+year", confirmed >= 1,
          f"confirmed={confirmed}")
    check("no provider contradicts the source identity", failed == 0,
          f"failed={failed}")


def load_record():
    here = Path(__file__).resolve()
    # Walk up from .../submissions/solutions/SOC-20582/artifacts/ to the
    # repo root that contains web/data/shards/social-sciences.json.
    shard = None
    for parent in here.parents:
        candidate = parent / "web" / "data" / "shards" / "social-sciences.json"
        if candidate.exists():
            shard = candidate
            break
    if shard is None:
        raise FileNotFoundError("social-sciences.json shard not found above artifact")
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


PINNING_TERMS = [
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass bar",
    "protocol", "sample size", "assay", "control group", "effect size",
    "tolerance", "stage weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome measure", "measurement",
    "population",
]
SUBJECT_TERMS = ["attention bias", "threat", "anxiety"]
PINNING_KEYS = {
    "hypothesis", "claim", "metric", "dataset", "threshold", "pass_bar",
    "protocol", "sample_size", "assay", "control_group", "effect_size",
    "tolerance", "stage_weighting", "baseline", "seed", "endpoint",
    "significance", "intervention", "outcome_measure", "measurement",
    "population",
}


def offline_mode():
    print("Offline catalog checks (no network)")
    rec = load_record()
    check("catalog record SOC-20582 found", rec is not None)
    if rec is None:
        return
    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier is pending placeholder",
          ver.get("verifier_repo") == "verifiers/pending/soc-20582",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria", "")
    check("criteria demand two-stage validation",
          "Two-stage validation" in criteria, criteria[:60])
    check("criteria contain the lab/expert disjunction",
          "experimental lab confirmation or expert review" in criteria)
    statement = rec.get("statement", "")
    check("statement is boilerplate frontier text",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))
    extra_keys = set(ver.keys()) & PINNING_KEYS
    check("verification object has zero pinning keys", not extra_keys,
          f"keys={sorted(ver.keys())}")
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", not present,
          f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", not present_subj,
          f"present={present_subj}")

    print("SYNTHETIC exact-fraction fixtures (labeled synthetic; "
          "arithmetic demonstration only, no empirical claim)")

    def verdict(scores, bars):
        return all(s >= b for s, b in zip(scores, bars))

    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC: stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          verdict(scores, lenient))
    check("SYNTHETIC: same scores fail strict bars (4/5, 3/4) — opposite verdict",
          not verdict(scores, strict))
    strong = (Fraction(9, 10), Fraction(9, 10))
    check("SYNTHETIC: control (9/10, 9/10) passes both bar sets",
          verdict(strong, lenient) and verdict(strong, strict))
    zero = (Fraction(0), Fraction(0))
    check("SYNTHETIC: control (0, 0) fails both bar sets",
          not verdict(zero, lenient) and not verdict(zero, strict))

    # Expert-only submission: screening 1, lab 0, expert 1.
    screening, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screening >= Fraction(1, 2) and (lab >= Fraction(1, 2)
                                                 or expert >= Fraction(1, 2))
    lab_required = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC: expert-only submission passes disjunctive (OR) reading",
          or_reading)
    check("SYNTHETIC: same submission fails lab-required reading — OR flip",
          not lab_required)

    # Stage-weighting rank flip: X(9,1) vs Y(5,5).
    def weighted(pair, weights):
        return sum(p * w for p, w in zip(pair, weights))

    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))
    w_a = (Fraction(9, 10), Fraction(1, 10))
    w_b = (Fraction(1, 10), Fraction(9, 10))
    check("SYNTHETIC: X outranks Y under stage weights (9/10, 1/10): 41/5 > 5",
          weighted(x, w_a) == Fraction(41, 5) and weighted(x, w_a) > weighted(y, w_a))
    check("SYNTHETIC: Y outranks X under stage weights (1/10, 9/10): 9/5 < 5 — rank flip",
          weighted(x, w_b) == Fraction(9, 5) and weighted(x, w_b) < weighted(y, w_b))


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_mode()
    else:
        live_mode()
        print("--- catalog checks also run offline-style for completeness ---")
        offline_mode()
    if checks_passed == checks_run and checks_run > 0:
        print(f"OVERALL: PASS ({checks_passed}/{checks_run} checks)")
        return 0
    print(f"OVERALL: FAIL ({checks_passed}/{checks_run} checks passed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
