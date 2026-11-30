#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20246 (Unsolved Science).

Entry: "The Grand Challenges in Socially Assistive Robotics" (2007,
OpenAlex W1174325445, no DOI). The catalog grades it tier1_formal /
exact_numeric_verifier with criteria "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation, submitted via
reproducible PR." This artifact shows, from the catalog record itself, that
the entry pins no statement, definitions/conventions, proof system/encoding,
or numeric target, so the literal criteria are target-blind and give
opposite verdicts under unstated bars.

Live mode (default): confirms the source identity via the OpenAlex API
(W1174325445 title + year). HTTP 429/404 are treated as SKIP; at least one
provider must CONFIRM.

Offline mode (--offline): catalog-record checks plus labeled SYNTHETIC
exact-fraction fixtures proving opposite verdicts:
  * score 3/5 passes bar 1/2 but fails bar 7/10 (controls 4/5 pass both,
    0 fails both);
  * an unrelated-lemma proof passes the literal criterion identically to
    an intended-target proof (target-blind), while a no-proof control
    fails;
  * X(9/10,1/10) vs Y(1/2,1/2) rank flip across metric weightings
    (9,1) vs (1,9): 41/50 > 1/2 but 9/50 < 1/2.

Python 3.12 standard library only. Prints OVERALL: PASS and exits 0 on
success.
"""

import argparse
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20246"
EXPECTED_TITLE = "The Grand Challenges in Socially Assistive Robotics"
EXPECTED_YEAR = 2007
OPENALEX_WORK = "W1174325445"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "claim",
]
SUBJECT_TERMS = [
    "socially assistive", "robotics", "robot", "grand challenge",
    "assistive",
]

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return ok


def load_record():
    here = Path(__file__).resolve()
    # submissions/solutions/SOC-20246/artifacts/<file> -> repo root is 4 up
    root = here.parents[4]
    shard = root / "web/data/shards/social-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def catalog_checks(rec):
    ver = rec.get("verification") or {}
    check("catalog id", rec.get("id") == PROBLEM_ID, rec.get("id", ""))
    check("catalog title", rec.get("title") == EXPECTED_TITLE, rec.get("title", ""))
    check("catalog year", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal",
          str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20246",
          str(ver.get("verifier_repo")))
    check("criteria demand formal proof",
          "Formal proof (Lean 4 / Coq)" in (ver.get("criteria") or ""),
          (ver.get("criteria") or "")[:80])
    pinning_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys",
          set(ver.keys()) == pinning_keys, f"keys={sorted(ver.keys())}")
    text = ((rec.get("statement") or "") + " " + (ver.get("criteria") or "")).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present == [],
          f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", subj == [],
          f"present={subj}")
    check("entry flags community audit needed",
          rec.get("spec_audit") == "community_audit_needed",
          str(rec.get("spec_audit")))


def live_checks():
    confirmed = 0
    skipped = 0
    failed = 0
    url = f"https://api.openalex.org/works/{OPENALEX_WORK}?select=id,title,publication_year,doi"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        title_ok = (payload.get("title") or "").strip().lower() == EXPECTED_TITLE.lower()
        year_ok = payload.get("publication_year") == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRM] OpenAlex {OPENALEX_WORK}: title exact, year "
                  f"{payload.get('publication_year')}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex {OPENALEX_WORK}: title={payload.get('title')!r} "
                  f"year={payload.get('publication_year')!r}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex {OPENALEX_WORK}: HTTP {e.code}")
        else:
            failed += 1
            print(f"[FAIL] OpenAlex {OPENALEX_WORK}: HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] OpenAlex {OPENALEX_WORK}: {type(e).__name__}: {e}")
    print(f"live: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms source identity",
          confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")


def synthetic_fixtures():
    print("--- SYNTHETIC exact-fraction fixtures (illustrative, not measurements) ---")
    # (1) Unstated numeric bar: score 3/5 passes 1/2, fails 7/10.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= Fraction(1, 2),
          f"{score} >= 1/2")
    check("SYNTHETIC score 3/5 fails bar 7/10", score < Fraction(7, 10),
          f"{score} < 7/10")
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # (2) Target-blind proof disjunct: the literal criterion accepts any
    # formal proof; nothing in the entry ties it to a specific statement.
    def literal_proof_verdict(has_proof):
        return bool(has_proof)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_proof_verdict(True) is True)
    check("SYNTHETIC intended-target proof passes identically",
          literal_proof_verdict(True) == literal_proof_verdict(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_proof_verdict(False) is False)
    # (3) Rank flip across unstated metric weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(pair, w):
        return (pair[0] * w[0] + pair[1] * w[1]) / (w[0] + w[1])

    xw1, yw1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    xw2, yw2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check("SYNTHETIC X beats Y under weighting (9,1)", xw1 > yw1,
          f"X={xw1} > Y={yw1}")
    check("SYNTHETIC X loses to Y under weighting (1,9)", xw2 < yw2,
          f"X={xw2} < Y={yw2}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="skip live provider checks")
    args = ap.parse_args()

    rec = load_record()
    catalog_checks(rec)
    if args.offline:
        print("[SKIP] live provider checks (--offline)")
    else:
        live_checks()
    synthetic_fixtures()

    n_ok = sum(RESULTS)
    n_all = len(RESULTS)
    if n_ok == n_all:
        print(f"OVERALL: PASS ({n_ok}/{n_all} checks)")
        return 0
    print(f"OVERALL: FAIL ({n_ok}/{n_all} checks passed)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
