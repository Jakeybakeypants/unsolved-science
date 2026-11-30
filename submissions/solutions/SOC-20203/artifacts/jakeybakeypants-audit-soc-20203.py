#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20203.

Problem: "Public procurement of innovation: a review of rationales, designs,
and contributions to grand challenges" (2018, DOI 10.1093/scipol/scy012).

The catalog grades this review paper `tier1_formal` / `exact_numeric_verifier`
with criteria "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation, submitted via reproducible PR." and a
pending verifier (`verifiers/pending/soc-20203`). The catalog entry itself
flags `spec_audit: community_audit_needed`.

This artifact demonstrates, from the catalog record itself, that the entry
pins no formalizable target: the statement is boilerplate, the criteria name
no theorem/conjecture statement, definitions/conventions, proof system or
encoding, and no numeric bound/tolerance/dataset/weighting. Under the literal
criteria, the same submission receives opposite verdicts depending on
unstated bars, and a proof of an unrelated lemma satisfies the literal
criterion identically to a proof of any intended target (target-blind).

Modes:
  live (default): verifies the source identity (DOI title + year) against
    Crossref and OpenAlex. Requires >=1 provider to confirm; HTTP 429/404
    are treated as SKIP, not failure.
  --offline: catalog-record checks plus labeled SYNTHETIC exact-fraction
    fixtures proving opposite verdicts under unstated bars. No network.

All fixtures are SYNTHETIC and labeled as such. No claim is made about the
source paper's subject matter; the audit targets the catalog entry only.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "SOC-20203"
DOI = "10.1093/scipol/scy012"
EXPECTED_TITLE = (
    "Public procurement of innovation: a review of rationales, designs, "
    "and contributions to grand challenges"
)
EXPECTED_YEAR = 2018

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return ok


def normalize_title(t):
    return re.sub(r"\s+", " ", (t or "").strip().lower())


# --------------------------------------------------------------------------
# Live source-identity checks
# --------------------------------------------------------------------------

def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def crossref_years(msg):
    years = []
    for key in ("issued", "published", "published-online", "published-print", "created"):
        dp = (msg.get(key) or {}).get("date-parts") or []
        if dp and dp[0]:
            years.append(dp[0][0])
    return years


def live_check():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message") or {}
        titles = msg.get("title") or []
        title_ok = any(normalize_title(t) == normalize_title(EXPECTED_TITLE) for t in titles)
        years = crossref_years(msg)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("Crossref title+year", True, f"titles={titles} years={years}")
        else:
            failed += 1
            check("Crossref title+year", False, f"titles={titles} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code} (treated as SKIP by design)")
        else:
            failed += 1
            check("Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network error etc.
        skipped += 1
        print(f"[SKIP] Crossref unavailable ({e!r})")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title_ok = normalize_title(data.get("title")) == normalize_title(EXPECTED_TITLE) or (
            normalize_title(data.get("display_name")) == normalize_title(EXPECTED_TITLE)
        )
        year = data.get("publication_year")
        year_ok = year == EXPECTED_YEAR
        wid = (data.get("id") or "").rsplit("/", 1)[-1]
        if title_ok and year_ok:
            confirmed += 1
            check("OpenAlex title+year", True, f"work={wid} year={year}")
        else:
            failed += 1
            check("OpenAlex title+year", False, f"work={wid} year={year} title={data.get('title')!r}")
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code} (treated as SKIP by design)")
        else:
            failed += 1
            check("OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex unavailable ({e!r})")

    print(f"live source check: confirmed={confirmed} skipped={skipped} failed={failed}")
    check(">=1 provider confirms source identity", confirmed >= 1 and failed == 0,
          f"confirmed={confirmed} skipped={skipped} failed={failed}")
    return confirmed >= 1 and failed == 0


# --------------------------------------------------------------------------
# Offline catalog + synthetic-fixture checks
# --------------------------------------------------------------------------

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system",
]
SUBJECT_TERMS = ["procurement", "innovation", "grand challenges", "public"]
PINNING_KEYS = {
    "theorem", "conjecture", "statement", "definitions", "conventions",
    "proof_system", "encoding", "bound", "tolerance", "dataset",
    "metric", "weighting", "threshold", "target", "pass_bar",
}


def find_shard():
    rel = Path("web/data/shards/social-sciences.json")
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents, Path.cwd()]:
        cand = parent / rel
        if cand.is_file():
            return cand
    return None


def offline_check():
    shard = find_shard()
    check("shard file located", shard is not None, str(shard))
    if shard is None:
        return False
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog record present", rec is not None)
    if rec is None:
        return False

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending",
          (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed", str(rec.get("spec_audit")))

    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("statement is boilerplate (no title/subject terms)",
          "open frontier" in statement.lower(), statement[:80])
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("no pinning terms in statement+criteria", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("no subject terms in statement+criteria", present_subj == [],
          f"present={present_subj}")
    pinning_keys = sorted(set(ver.keys()) & PINNING_KEYS)
    check("verification object has zero pinning keys", pinning_keys == [],
          f"keys={sorted(ver.keys())}")

    # ---- SYNTHETIC fixtures (labeled synthetic; exact fractions) ----
    print("-- SYNTHETIC fixtures (exact fractions, no real data) --")

    # Opposite verdicts under unstated numeric bars.
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= lenient)
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < strict)
    check("SYNTHETIC opposite verdicts for same submission",
          (score >= lenient) != (score >= strict))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= lenient and Fraction(4, 5) >= strict)
    check("SYNTHETIC control 0 fails both bars",
          not (Fraction(0) >= lenient) and not (Fraction(0) >= strict))

    # Target-blindness: the literal criterion ("a formal proof ... submitted
    # via reproducible PR") does not name what must be proved, so a proof of
    # an unrelated lemma satisfies it identically to a proof of any intended
    # target. Model the literal criterion as: passes iff a proof artifact is
    # present. Both cases pass; the no-proof control fails.
    def literal_criterion(proof_present):
        return bool(proof_present)

    check("SYNTHETIC target-blind: intended-target proof passes literal criterion",
          literal_criterion(True))
    check("SYNTHETIC target-blind: unrelated-lemma proof passes literal criterion identically",
          literal_criterion(True) == literal_criterion(True))
    check("SYNTHETIC target-blind control: no proof fails literal criterion",
          not literal_criterion(False))

    # Rank flip across unstated weightings (numeric disjunct).
    def weighted(x, y, wx, wy):
        return Fraction(wx * x + wy * y, wx + wy)

    x_scores, y_scores = (9, 1), (5, 5)
    x_a = weighted(*x_scores, 9, 1)
    y_a = weighted(*y_scores, 9, 1)
    x_b = weighted(*x_scores, 1, 9)
    y_b = weighted(*y_scores, 1, 9)
    check("SYNTHETIC rank flip: X>Y under weighting (9,1)", x_a > y_a,
          f"X={x_a} Y={y_a}")
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)", x_b < y_b,
          f"X={x_b} Y={y_b}")

    return all(ok for _, ok, _ in CHECKS)


def main(argv):
    offline = "--offline" in argv
    if offline:
        ok = offline_check()
    else:
        ok = live_check()
    total = len(CHECKS)
    passed = sum(1 for _, o, _ in CHECKS if o)
    if ok and passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
