#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20242.

Live mode: verifies the source paper identity (DOI 10.1002/jls.21609,
"Addressing Grand Challenges' Paradoxes: Leadership Skills to Manage
Inconsistencies", 2019) via Crossref and OpenAlex. Requires >=1 provider
to confirm; HTTP 429/404 are treated as SKIP.

Offline mode (--offline): checks the SOC-20242 catalog entry itself
(tier3_hybrid_lab grading with no pinned claim/metric/dataset/pass bars/
protocol and a pending verifier) and runs labeled SYNTHETIC exact-fraction
fixtures proving that the literal two-stage criteria admit opposite
verdicts under unstated bars, under the lab-vs-expert-review disjunction,
and under unstated stage weighting.

Python 3.12 standard library only. No claim is made about the source
paper's subject matter; the audit concerns only the catalog entry's
acceptance criteria.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1002/jls.21609"
EXPECTED_TITLE = "Addressing Grand Challenges\u2019 Paradoxes: Leadership Skills to Manage Inconsistencies"
EXPECTED_YEAR = 2019
PROBLEM_ID = "SOC-20242"

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" :: {detail}"
    print(line)
    return bool(ok)


def normalize_title(t):
    t = (t or "").lower()
    t = t.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-spec-audit/1.0 (mailto:Jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0
    skipped = 0
    failed = 0
    expected_norm = normalize_title(EXPECTED_TITLE)

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title_ok = any(normalize_title(t) == expected_norm for t in titles)
        years = []
        for key in ("published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            check("live Crossref title+year", True, f"years={years} CONFIRMED")
        else:
            failed += 1
            check("live Crossref title+year", False, f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            check("live Crossref title+year", True, f"HTTP {e.code} SKIP")
        else:
            failed += 1
            check("live Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.
        skipped += 1
        check("live Crossref title+year", True, f"SKIP ({type(e).__name__})")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = normalize_title(title) == expected_norm
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        wid = data.get("id", "")
        if title_ok and year_ok:
            confirmed += 1
            check("live OpenAlex title+year", True, f"{wid} year={year} CONFIRMED")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            check("live OpenAlex title+year", True, f"HTTP {e.code} SKIP")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        check("live OpenAlex title+year", True, f"SKIP ({type(e).__name__})")

    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live >=1 provider confirmed", confirmed >= 1, f"confirmed={confirmed}")


def find_shard():
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        cand = parent / "web" / "data" / "shards" / "social-sciences.json"
        if cand.exists():
            return cand
    return None


def offline_check():
    shard = find_shard()
    check("catalog shard found", shard is not None, str(shard) if shard else "missing")
    if shard is None:
        return
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record SOC-20242 present", rec is not None)
    if rec is None:
        return

    check("catalog title matches", normalize_title(rec.get("title", "")) == normalize_title(EXPECTED_TITLE), rec.get("title", ""))
    check("catalog year 2019", rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    check("catalog status open", rec.get("status") == "open", str(rec.get("status")))
    check("catalog flags community_audit_needed", rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))

    ver = rec.get("verification") or {}
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20242", str(ver.get("verifier_repo")))

    pinning_keys = {"metric", "dataset", "threshold", "pass_bar", "protocol", "hypothesis", "claim", "sample_size", "baseline", "seed"}
    present_keys = sorted(pinning_keys & set(ver.keys()))
    check("verification object has zero pinning keys", present_keys == [], f"keys={sorted(ver.keys())} pinning={present_keys}")

    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("criteria is two-stage lab text", "Two-stage validation" in criteria and "lab confirmation or expert review" in criteria, criteria)
    check("statement is boilerplate frontier text", "Peer-reviewed open frontier" in statement, statement[:80])

    text = (statement + " " + criteria).lower()
    pinning_terms = ["hypothesis", "claim", "metric", "dataset", "threshold", "pass bar", "protocol",
                     "sample size", "assay", "control group", "effect size", "tolerance",
                     "stage weighting", "baseline", "seed", "endpoint", "significance",
                     "intervention", "outcome measure", "measurement", "population",
                     "accuracy", "error rate", "refutation"]
    present = [t for t in pinning_terms if t in text]
    check("statement+criteria name no pinning term", present == [], f"present={present}")

    subject_terms = ["grand challenge", "leadership", "paradox", "inconsistenc", "strategic management"]
    # The field label "Strategic Management" appears in the boilerplate; subject
    # terms proper to the paper must be absent from statement+criteria.
    subj = [t for t in subject_terms if t in text]
    check("statement+criteria name no paper-subject term (except field label)",
          set(subj) <= {"strategic management"}, f"present={subj}")

    src = ((rec.get("sources") or [{}])[0].get("url") or "")
    check("source is the DOI", DOI in src, src)

    # ---- SYNTHETIC exact-fraction fixtures (labeled synthetic) ----
    print("SYNTHETIC fixtures (exact fractions, not paper data):")

    def two_stage(screen, lab, bar_screen, bar_lab):
        return screen >= bar_screen and lab >= bar_lab

    # Stage scores pass lenient bars, fail strict bars -> opposite verdicts.
    s, l = Fraction(7, 10), Fraction(3, 5)
    lenient = two_stage(s, l, Fraction(1, 2), Fraction(1, 2))
    strict = two_stage(s, l, Fraction(4, 5), Fraction(3, 4))
    check("SYNTHETIC stage scores (7/10,3/5) pass lenient bars (1/2,1/2)", lenient is True)
    check("SYNTHETIC stage scores (7/10,3/5) fail strict bars (4/5,3/4)", strict is False)
    check("SYNTHETIC opposite verdicts under unstated bars", lenient != strict)

    # Controls: high scores pass both; zero fails both.
    check("SYNTHETIC control (9/10,9/10) passes both bar sets",
          two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(1, 2), Fraction(1, 2))
          and two_stage(Fraction(9, 10), Fraction(9, 10), Fraction(4, 5), Fraction(3, 4)))
    check("SYNTHETIC control (0,0) fails both bar sets",
          not two_stage(Fraction(0), Fraction(0), Fraction(1, 2), Fraction(1, 2))
          and not two_stage(Fraction(0), Fraction(0), Fraction(4, 5), Fraction(3, 4)))

    # Expert-only submission: passes OR-reading, fails lab-required reading.
    screen, lab, expert = Fraction(1), Fraction(0), Fraction(1)
    or_reading = screen >= Fraction(1, 2) and (lab >= Fraction(1, 2) or expert >= Fraction(1, 2))
    lab_required = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    check("SYNTHETIC expert-only passes OR-reading", or_reading is True)
    check("SYNTHETIC expert-only fails lab-required reading", lab_required is False)
    check("SYNTHETIC disjunction flip", or_reading != lab_required)

    # Stage-weighting rank flip.
    X = (Fraction(9, 10), Fraction(1, 10))
    Y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w1, w2):
        return (w1 * pair[0] + w2 * pair[1]) / (w1 + w2)

    x_a, y_a = weighted(X, 9, 1), weighted(Y, 9, 1)   # screening-heavy
    x_b, y_b = weighted(X, 1, 9), weighted(Y, 1, 9)   # lab-heavy
    check("SYNTHETIC X>Y under screening-heavy weighting (9,1)", x_a > y_a, f"X={x_a} Y={y_a}")
    check("SYNTHETIC X<Y under lab-heavy weighting (1,9)", x_b < y_b, f"X={x_b} Y={y_b}")
    check("SYNTHETIC stage-weighting rank flip", (x_a > y_a) != (x_b > y_b))


def main():
    offline = "--offline" in sys.argv
    if offline:
        offline_check()
    else:
        live_check()
    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
