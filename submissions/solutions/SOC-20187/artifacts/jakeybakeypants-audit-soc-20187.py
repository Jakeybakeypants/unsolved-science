#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20187 (Unsolved Science).

Target: "The Grand Challenge for Research on the Future of Coaching"
(The Journal of Applied Behavioral Science, 2022; DOI 10.1177/00218863221079937).

Claim audited: the catalog grades this research-agenda article as
tier3_hybrid_lab / protocol_peer_review, requiring "Two-stage validation:
reproducible in-silico / analytical screening followed by experimental lab
confirmation or expert review", while the catalog statement and criteria name
no hypothesis, metric, dataset, protocol, threshold, or pass bar, and the
verifier is still verifiers/pending/soc-20187. As written the entry is
unmeasurable: the same submission receives opposite verdicts under unstated
bars, disjunction readings, and stage weightings.

This script (Python 3.12 standard library only, deterministic):
  * verifies the source identity live via Crossref and OpenAlex (title + year;
    HTTP 429 counts as SKIP, at least one provider must confirm);
  * checks the catalog entry itself (tier, adapter, pending verifier, no
    pinning keys, statement/criteria name no measurable quantity);
  * with --offline, proves the opposite-verdict flips with exact synthetic
    fixtures (fractions.Fraction). All fixtures are SYNTHETIC and labeled as
    such; no claim about coaching research is made.

Usage:
  python3.12 jakeybakeypants-audit-soc-20187.py            # live checks
  python3.12 jakeybakeypants-audit-soc-20187.py --offline  # exact test, no net

Exit code 0 and "OVERALL: PASS" iff every check passes.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/00218863221079937"
EXPECTED_TITLE = "The Grand Challenge for Research on the Future of Coaching"
EXPECTED_YEAR = 2022
PROBLEM_ID = "SOC-20187"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)
    return ok


def norm_title(s):
    return " ".join("".join(c if c.isalnum() else " " for c in s.lower()).split())


# ---------------------------------------------------------------- live checks

def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Muse-SpecAudit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        title = (msg.get("title") or [""])[0]
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        if check("Crossref title+year", ok, f"{title!r} ({year})"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("[SKIP] Crossref rate-limited (429)")
        else:
            check("Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network error etc.
        check("Crossref title+year", False, repr(e))
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = work.get("title") or work.get("display_name") or ""
        year = work.get("publication_year")
        ok = norm_title(title) == norm_title(EXPECTED_TITLE) and year == EXPECTED_YEAR
        if check("OpenAlex title+year", ok, f"{title!r} ({year}) {work.get('id')}"):
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("[SKIP] OpenAlex rate-limited (429)")
        else:
            check("OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        check("OpenAlex title+year", False, repr(e))
    check("at least one live provider confirms identity", confirmed >= 1,
          f"{confirmed} provider(s) confirmed")


# ------------------------------------------------------------- catalog checks

def catalog_checks():
    repo_root = Path(__file__).resolve().parents[4]
    shard = repo_root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if not check("catalog entry exists", entry is not None, PROBLEM_ID):
        return
    check("catalog title matches source", entry.get("title") == EXPECTED_TITLE,
          repr(entry.get("title")))
    check("catalog year matches source", entry.get("publication_year") == EXPECTED_YEAR,
          repr(entry.get("publication_year")))
    ver = entry.get("verification") or {}
    check("graded tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", repr(ver.get("tier")))
    check("adapter protocol_peer_review", ver.get("adapter") == "protocol_peer_review",
          repr(ver.get("adapter")))
    check("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/soc-20187",
          repr(ver.get("verifier_repo")))
    pinning_keys = set(ver) - {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    check("verification object has no pinning keys", not pinning_keys,
          f"extra keys: {sorted(pinning_keys)}")
    text = f"{entry.get('statement', '')} {ver.get('criteria', '')}".lower()
    absent_terms = ["hypothesis", "metric", "dataset", "protocol", "threshold",
                    "pass bar", "tolerance", "sample size", "effect size", "p-value"]
    present = [t for t in absent_terms if t in text]
    check("statement+criteria name no measurable quantity", not present,
          f"found: {present}")
    check("statement is boilerplate (never mentions the paper's subject)",
          "coaching" not in (entry.get("statement") or "").lower(),
          repr(entry.get("statement")))


# --------------------------------------------------------- synthetic fixtures

def two_stage_verdict(screen, lab, screen_bar, lab_bar):
    return screen >= screen_bar and lab >= lab_bar


def synthetic_checks():
    print("SYNTHETIC fixtures below (exact fractions; no real data, no coaching claim):")
    # 1. Unstated pass bars flip the verdict on one fixed submission.
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage_verdict(screen, lab, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage_verdict(screen, lab, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC: (7/10, 3/5) passes lenient bars (1/2, 1/2)", lenient is True)
    check("SYNTHETIC: (7/10, 3/5) fails strict bars (4/5, 3/4)", strict is False)
    check("SYNTHETIC: control (9/10, 9/10) passes both bar sets",
          two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage_verdict(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC: control (0, 0) fails both bar sets",
          not two_stage_verdict(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage_verdict(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))
    # 2. The "lab confirmation or expert review" disjunction admits no-lab work.
    screen_pass, lab_done, expert_done = True, False, True
    or_reading = screen_pass and (lab_done or expert_done)
    lab_required = screen_pass and lab_done
    check("SYNTHETIC: expert-only submission passes OR-reading", or_reading is True)
    check("SYNTHETIC: expert-only submission fails lab-required reading", lab_required is False)
    # 3. Unstated stage weighting flips candidate ranking.
    x = (Fraction(9, 10), Fraction(1, 10))   # strong screening, weak lab
    y = (Fraction(5, 10), Fraction(5, 10))   # balanced
    w_screen_heavy = (Fraction(9, 10), Fraction(1, 10))
    w_lab_heavy = (Fraction(1, 10), Fraction(9, 10))
    def combine(c, w):
        return c[0] * w[0] + c[1] * w[1]
    check("SYNTHETIC: screen-heavy weighting ranks X above Y (82/100 > 50/100)",
          combine(x, w_screen_heavy) == Fraction(82, 100)
          and combine(y, w_screen_heavy) == Fraction(50, 100)
          and combine(x, w_screen_heavy) > combine(y, w_screen_heavy))
    check("SYNTHETIC: lab-heavy weighting ranks X below Y (18/100 < 50/100)",
          combine(x, w_lab_heavy) == Fraction(18, 100)
          and combine(y, w_lab_heavy) == Fraction(50, 100)
          and combine(x, w_lab_heavy) < combine(y, w_lab_heavy))


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        print("Mode: offline exact test (no network)")
    else:
        print("Mode: live source check")
        live_checks()
    catalog_checks()
    synthetic_checks()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing check(s))")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
