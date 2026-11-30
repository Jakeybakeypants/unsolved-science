#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20176 (Unsolved Science).

SOC-20176: "Grand challenges and platform ecosystems: Scaling solutions for
wicked ecological and societal problems" (2023, DOI 10.1111/jpim.12682).

Audit claim: the catalog entry is graded tier3_hybrid_lab with criteria
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review.", but the
entry names no hypothesis, metric, dataset, threshold, pass bar, or
protocol, and the verifier is pending. The literal criteria therefore
admit opposite verdicts under unstated bars. This artifact demonstrates
that concretely:

  * Live mode (default): verifies the source identity (exact title +
    year 2023) against Crossref and OpenAlex. Requires >=1 provider to
    CONFIRM; HTTP 429/404 are treated as SKIP; a title/year mismatch is
    a FAIL.
  * Offline mode (--offline): checks the catalog record itself and runs
    labeled SYNTHETIC exact-fraction fixtures proving opposite verdicts
    under unstated bars (lenient vs strict stage bars, lab-vs-expert
    disjunction, stage weighting rank flip). All fixture numbers are
    synthetic and make no claim about the source paper.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success; prints OVERALL: FAIL and exits 1 otherwise.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1111/jpim.12682"
EXPECTED_TITLE = (
    "Grand challenges and platform ecosystems: Scaling solutions for "
    "wicked ecological and societal problems"
)
EXPECTED_YEAR = 2023
PROBLEM_ID = "SOC-20176"


def norm_title(t):
    """Lowercase, collapse whitespace, strip punctuation for comparison."""
    t = re.sub(r"[^a-z0-9 ]", " ", t.lower())
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url, timeout=20):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (Jakeybakeypants)",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def check_crossref():
    """Return (status, detail): status in CONFIRMED / SKIP / FAIL."""
    url = "https://api.crossref.org/works/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"Crossref HTTP {e.code} for DOI {DOI}"
        return "FAIL", f"Crossref HTTP {e.code} for DOI {DOI}"
    except Exception as e:  # network errors etc.
        return "SKIP", f"Crossref unreachable: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    if not titles:
        return "FAIL", "Crossref record has no title"
    title_ok = norm_title(titles[0]) == norm_title(EXPECTED_TITLE)
    years = set()
    for key in ("published", "published-print", "published-online",
                "issued", "created"):
        d = msg.get(key, {}).get("date-parts")
        if d and d[0] and isinstance(d[0][0], int):
            years.add(d[0][0])
    year_ok = EXPECTED_YEAR in years
    if title_ok and year_ok:
        return "CONFIRMED", (
            f"Crossref exact title match, years {sorted(years)} "
            f"(catalog year {EXPECTED_YEAR})"
        )
    return "FAIL", (
        f"Crossref mismatch: title_ok={title_ok} title={titles[0]!r} "
        f"years={sorted(years)} expected_year={EXPECTED_YEAR}"
    )


def check_openalex():
    """Return (status, detail): status in CONFIRMED / SKIP / FAIL."""
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"OpenAlex HTTP {e.code} for DOI {DOI}"
        return "FAIL", f"OpenAlex HTTP {e.code} for DOI {DOI}"
    except Exception as e:
        return "SKIP", f"OpenAlex unreachable: {e}"
    title = data.get("title") or data.get("display_name") or ""
    title_ok = norm_title(title) == norm_title(EXPECTED_TITLE)
    year = data.get("publication_year")
    year_ok = year == EXPECTED_YEAR
    wid = (data.get("id") or "").rsplit("/", 1)[-1]
    if title_ok and year_ok:
        return "CONFIRMED", (
            f"OpenAlex ({wid}) exact title match, year {year}"
        )
    return "FAIL", (
        f"OpenAlex mismatch: title_ok={title_ok} title={title!r} "
        f"year={year} expected_year={EXPECTED_YEAR}"
    )


def run_live():
    checks = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        status, detail = fn()
        print(f"[{status}] {name}: {detail}")
        checks.append(status)
    confirmed = checks.count("CONFIRMED")
    skipped = checks.count("SKIP")
    failed = checks.count("FAIL")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    if confirmed >= 1 and failed == 0:
        print("OVERALL: PASS")
        return 0
    print("OVERALL: FAIL")
    return 1


# ---------------------------------------------------------------- offline

def load_catalog_record():
    here = Path(__file__).resolve()
    # submissions/solutions/SOC-20176/artifacts/<this file> -> repo root
    root = here.parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise RuntimeError(f"{PROBLEM_ID} not found in {shard}")


def run_offline():
    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] {name}" + (f" -- {detail}" if detail else ""))

    rec = load_catalog_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    # --- catalog checks -------------------------------------------------
    check("catalog id is SOC-20176", rec.get("id") == "SOC-20176")
    check("catalog title matches source title",
          norm_title(rec.get("title") or "") == norm_title(EXPECTED_TITLE))
    check("catalog year is 2023", rec.get("publication_year") == 2023)
    check("catalog source DOI is 10.1111/jpim.12682",
          any(DOI in (s.get("url") or "") for s in rec.get("sources") or []))
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("adapter is protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review")
    check("verifier is pending (not implemented)",
          (ver.get("verifier_repo") or "") == "verifiers/pending/soc-20176")
    check("criteria are the generic two-stage tier3 text",
          criteria == ("Two-stage validation: reproducible in-silico / "
                       "analytical screening followed by experimental lab "
                       "confirmation or expert review."),
          criteria)
    pinning_keys = [k for k in ver if k not in (
        "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo")]
    check("verification object has zero pinning keys", pinning_keys == [],
          f"keys={sorted(ver)}")
    text = (statement + " " + criteria).lower()
    pinning_terms = [
        "hypothesis", "metric", "dataset", "threshold", "pass bar",
        "protocol", "sample size", "effect size", "tolerance",
        "baseline", "seed", "endpoint", "significance", "intervention",
        "outcome measure", "stage weighting", "assay", "control group",
        "claim",
    ]
    present = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning terms", present == [],
          f"present={present}")
    subject_terms = ["platform", "ecosystem", "grand challenge", "wicked"]
    present_subj = [t for t in subject_terms if t in text]
    check("statement+criteria name no subject terms", present_subj == [],
          f"present={present_subj}")
    check("entry flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    check("statement is boilerplate (no paper-specific content)",
          statement.startswith("Peer-reviewed open frontier"))

    # --- synthetic fixtures (exact fractions, labeled SYNTHETIC) --------
    print("SYNTHETIC fixtures below: invented numbers, no claim about "
          "the source paper.")

    def two_stage(screen, lab, bar_screen, bar_lab):
        return screen >= bar_screen and lab >= bar_lab

    # Fixture 1: same stage scores, opposite verdicts under unstated bars.
    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(s, l, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10, 3/5) pass lenient bars (1/2, 1/2)",
          lenient is True)
    check("SYNTHETIC same scores fail strict bars (4/5, 3/4)",
          strict is False)
    check("SYNTHETIC opposite verdicts from unstated bars alone",
          lenient != strict)

    # Fixture 2: controls.
    check("SYNTHETIC control (9/10, 9/10) passes both bar sets",
          two_stage(Fraction(9, 10), Fraction(9, 10),
                    Fraction(1, 2), Fraction(1, 2))
          and two_stage(Fraction(9, 10), Fraction(9, 10),
                        Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control (0, 0) fails both bar sets",
          not two_stage(Fraction(0), Fraction(0),
                        Fraction(1, 2), Fraction(1, 2))
          and not two_stage(Fraction(0), Fraction(0),
                            Fraction(4, 5), Fraction(3, 4)))

    # Fixture 3: lab-vs-expert disjunction ("...lab confirmation OR
    # expert review" vs a lab-required reading).
    screen, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screen >= Fraction(1, 2) and (lab >= Fraction(1, 2)
                                               or expert >= Fraction(1, 2))
    lab_required = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only submission passes OR-reading",
          or_reading is True)
    check("SYNTHETIC expert-only submission fails lab-required reading",
          lab_required is False)
    check("SYNTHETIC disjunction alone flips the verdict",
          or_reading != lab_required)

    # Fixture 4: stage-weighting rank flip.
    X = (9, 1)
    Y = (5, 5)

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    x1, y1 = weighted(X, (9, 1)), weighted(Y, (9, 1))
    x2, y2 = weighted(X, (1, 9)), weighted(Y, (1, 9))
    check("SYNTHETIC weights (9,1): X beats Y (82 > 50)",
          (x1, y1) == (82, 50) and x1 > y1)
    check("SYNTHETIC weights (1,9): X loses to Y (18 < 50)",
          (x2, y2) == (18, 50) and x2 < y2)
    check("SYNTHETIC unstated stage weighting flips the ranking",
          (x1 > y1) != (x2 > y2))

    n_pass = sum(results)
    n_total = len(results)
    if n_pass == n_total:
        print(f"OVERALL: PASS ({n_pass}/{n_total} checks)")
        return 0
    print(f"OVERALL: FAIL ({n_pass}/{n_total} checks)")
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures offline")
    args = ap.parse_args()
    if args.offline:
        return run_offline()
    return run_live()


if __name__ == "__main__":
    sys.exit(main())
