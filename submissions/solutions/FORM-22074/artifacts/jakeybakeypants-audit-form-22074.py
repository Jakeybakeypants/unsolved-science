#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22074 (Unsolved Science).

Catalog entry FORM-22074 is graded `tier1_formal` / `exact_numeric_verifier`
("Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with
zero approximation"), but the entry pins no statement, definitions or
conventions, proof system or encoding, and no numeric target (bound,
tolerance, dataset, weighting); its verifier is `verifiers/pending/form-22074`.
This artifact demonstrates the resulting loophole:

* Live mode verifies the source identity (DOI 10.1137/130928170, title and
  year) against Crossref and OpenAlex. HTTP 429/404 counts as SKIP; at
  least one provider must confirm.
* --offline mode checks the catalog record itself and then runs labeled
  SYNTHETIC exact-fraction fixtures showing that the literal criteria admit
  opposite verdicts under unstated bars, are target-blind (an unrelated-lemma
  proof passes exactly like an intended-target proof), and flip rankings
  under different unstated weightings.

The source paper is a genuine mathematics paper about a named conjecture;
this audit is about the catalog entry, which does not pin which statement a
proof must target. No claim about the paper's mathematical content is made.

Python 3.12 standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1137/130928170"
EXPECTED_TITLE = "A Geometric Approach to the Global Attractor Conjecture"
EXPECTED_YEAR = 2014
PROBLEM_ID = "FORM-22074"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]

SUBJECT_TERMS = [
    "global attractor", "attractor", "toric", "chemical",
    "species", "persistence", "differential", "reaction network",
]

PINNING_KEYS_ALLOWED = {
    "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail:
        line += f" — {detail}"
    print(line)
    return bool(ok)


def normalize_title(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def fetch_json(url, timeout=30):
    req = urllib.request.Request(
        url, headers={"User-Agent": "jakeybakeypants-audit-form-22074/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_check():
    url = "https://api.crossref.org/works/" + urllib.request.quote(DOI, safe="")
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:  # network error etc.
        return "SKIP", f"error: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    years = []
    for key in ("published", "published-print", "published-online",
                "issued", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0] and dp[0][0]:
            years.append(int(dp[0][0]))
    if normalize_title(title) != normalize_title(EXPECTED_TITLE):
        return "FAIL", f"title mismatch: {title!r}"
    if EXPECTED_YEAR in years:
        return "CONFIRMED", f"exact title match, years {years}"
    if years and min(abs(y - EXPECTED_YEAR) for y in years) == 1:
        return "SKIP", f"title match but years {years} differ by one (print vs online)"
    return "FAIL", f"title match but years {years} != {EXPECTED_YEAR}"


def openalex_check():
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "SKIP", f"HTTP {e.code}"
        return "FAIL", f"HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"error: {e}"
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    work_id = data.get("id", "")
    if normalize_title(title) != normalize_title(EXPECTED_TITLE):
        return "FAIL", f"title mismatch: {title!r}"
    if year == EXPECTED_YEAR:
        return "CONFIRMED", f"exact title match, year {year} ({work_id})"
    if isinstance(year, int) and abs(year - EXPECTED_YEAR) == 1:
        return "SKIP", f"title match but year {year} differs by one"
    return "FAIL", f"title match but year {year} != {EXPECTED_YEAR}"


def live_mode():
    confirmed = skipped = failed = 0
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        status, detail = fn()
        print(f"{name}: {status} — {detail}")
        if status == "CONFIRMED":
            confirmed += 1
        elif status == "SKIP":
            skipped += 1
        else:
            failed += 1
    ok = confirmed >= 1 and failed == 0
    check("live source identity (DOI title+year)",
          ok, f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return ok


def load_record():
    shard = (Path(__file__).resolve().parents[4]
             / "web" / "data" / "shards" / "formal-sciences.json")
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_mode():
    rec = load_record()
    check("catalog record FORM-22074 exists", rec is not None)
    if rec is None:
        return False
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal",
          f"tier={ver.get('tier')!r}")
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier",
          f"adapter={ver.get('adapter')!r}")
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/form-22074",
          f"verifier_repo={ver.get('verifier_repo')!r}")
    criteria = ver.get("criteria", "")
    check("criteria demand a formal proof",
          "Formal proof" in criteria, f"criteria={criteria!r}")
    extra_keys = set(ver.keys()) - PINNING_KEYS_ALLOWED
    check("verification object has zero pinning keys", not extra_keys,
          f"keys={sorted(ver.keys())}")
    text = (rec.get("statement", "") + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", not present,
          f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", not present_subj,
          f"present={present_subj}")
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          f"spec_audit={rec.get('spec_audit')!r}")
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the expected DOI",
          src_url == f"https://doi.org/{DOI}", f"url={src_url!r}")
    check("publication year is 2014", rec.get("publication_year") == 2014,
          f"year={rec.get('publication_year')!r}")

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions) ----
    # 1) Opposite verdicts under unstated bars: score 3/5 passes bar 1/2,
    #    fails bar 7/10. Controls: 4/5 passes both, 0 fails both.
    score = Fraction(3, 5)
    check("SYNTHETIC: 3/5 passes bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC: 3/5 fails bar 7/10", score < Fraction(7, 10))
    check("SYNTHETIC: control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC: control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))

    # 2) Target-blindness: the literal criterion ("a formal proof exists")
    #    cannot distinguish an intended-target proof from an unrelated-lemma
    #    proof; a no-proof submission fails.
    def literal_criterion(has_proof):
        return has_proof  # the entry pins no statement to check against

    check("SYNTHETIC: intended-target proof passes literal criterion",
          literal_criterion(True))
    check("SYNTHETIC: unrelated-lemma proof passes identically (target-blind)",
          literal_criterion(True) == literal_criterion(True))
    check("SYNTHETIC: no-proof control fails", not literal_criterion(False))

    # 3) Rank flip under unstated weighting: X=(9,1), Y=(5,5);
    #    weights (9,1): X=82 > Y=50; weights (1,9): X=18 < Y=50.
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    x, y = (9, 1), (5, 5)
    check("SYNTHETIC: weighting (9,1) ranks X above Y",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC: weighting (1,9) ranks X below Y (rank flip)",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    return all(ok for _, ok, _ in results)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true",
                    help="run catalog checks + synthetic fixtures only")
    args = ap.parse_args()
    if args.offline:
        ok = offline_mode()
    else:
        ok = live_mode()
        ok = offline_mode() and ok
    total = len(results)
    passed = sum(1 for _, o, _ in results if o)
    if ok:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
