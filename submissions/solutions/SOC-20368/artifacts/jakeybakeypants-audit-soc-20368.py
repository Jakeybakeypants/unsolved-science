#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20368 (Unsolved Science).

Catalog entry SOC-20368 -- "Flexibility - Grand Challenge for Product
Design and Production: Review and Status" (2023, DOI
10.1016/j.procir.2023.05.003) -- is graded tier1_formal with criteria
"Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification
with zero approximation, submitted via reproducible PR", while its
statement is boilerplate, its verifier is verifiers/pending/soc-20368,
and neither statement nor criteria pin any formalizable target (no
theorem/conjecture statement, model, dataset, metric, bound,
tolerance, encoding, or weighting). The literal criteria are therefore
target-blind and admit opposite verdicts under unstated bars.

Modes:
  live (default): verify the source identity (title + year) against
      Crossref and OpenAlex. HTTP 429/404 or network errors are SKIP;
      at least one provider must CONFIRM and none may FAIL.
  --offline: catalog checks on the shard record plus SYNTHETIC
      exact-fraction fixtures (labeled synthetic; they make no claim
      about the source paper's subject matter) proving opposite
      verdicts under unstated bars, target-blindness, and a weighting
      rank flip.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS"
on success; exit 1 otherwise.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.procir.2023.05.003"
EXPECTED_TITLE = "Flexibility - Grand Challenge for Product Design and Production: Review and Status"
EXPECTED_YEAR = 2023
PROBLEM_ID = "SOC-20368"
SHARD_REL = "web/data/shards/social-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "flexibility", "product design", "production",
]

CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


def normalize_title(s):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s.lower())).strip()


def fetch_json(url):
    """Return (status, payload). status in {ok, skip, error}."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-spec-audit/1.0 (mailto:none)"}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return "ok", json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code in (404, 429):
            return "skip", f"HTTP {e.code}"
        return "error", f"HTTP {e.code}"
    except Exception as e:  # network error etc. -> SKIP
        return "skip", f"{type(e).__name__}: {e}"


def live_check():
    confirmed = failed = skipped = 0

    status, payload = fetch_json(f"https://api.crossref.org/works/{DOI}")
    if status == "ok":
        msg = payload.get("message", {})
        titles = msg.get("title") or []
        title_ok = bool(titles) and normalize_title(titles[0]) == normalize_title(EXPECTED_TITLE)
        years = []
        for key in ("published", "published-print", "published-online", "issued"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and dp[0][0]:
                years.append(dp[0][0])
        year_ok = any(abs(y - EXPECTED_YEAR) <= 1 for y in years)
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] Crossref: title match, years={years}")
        else:
            failed += 1
            print(f"[FAILED] Crossref: title_ok={title_ok} years={years} title={titles[:1]}")
    elif status == "skip":
        skipped += 1
        print(f"[SKIP] Crossref: {payload}")
    else:
        failed += 1
        print(f"[FAILED] Crossref: {payload}")

    status, payload = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
    if status == "ok":
        title_ok = normalize_title(payload.get("title") or "") == normalize_title(EXPECTED_TITLE)
        year = payload.get("publication_year")
        year_ok = year is not None and abs(year - EXPECTED_YEAR) <= 1
        if title_ok and year_ok:
            confirmed += 1
            print(f"[CONFIRMED] OpenAlex: {payload.get('id')} title match, year={year}")
        else:
            failed += 1
            print(f"[FAILED] OpenAlex: title_ok={title_ok} year={year}")
    elif status == "skip":
        skipped += 1
        print(f"[SKIP] OpenAlex: {payload}")
    else:
        failed += 1
        print(f"[FAILED] OpenAlex: {payload}")

    ok = confirmed >= 1 and failed == 0
    check("live source identity (Crossref/OpenAlex)", ok,
          f"confirmed={confirmed} failed={failed} skipped={skipped}")
    return ok


def find_shard():
    here = Path.cwd()
    for base in [here, *here.parents]:
        cand = base / SHARD_REL
        if cand.exists():
            return cand
    return None


def offline_check():
    shard = find_shard()
    check("catalog shard located", shard is not None, str(shard))
    if shard is None:
        return False
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    rec = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("SOC-20368 record present", rec is not None)
    if rec is None:
        return False

    check("title matches expected", rec.get("title") == EXPECTED_TITLE)
    check("publication_year 2023", rec.get("publication_year") == EXPECTED_YEAR)
    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier pending",
          ver.get("verifier_repo") == "verifiers/pending/soc-20368",
          str(ver.get("verifier_repo")))
    check("verification object has zero pinning keys",
          set(ver) == {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"},
          f"keys={sorted(ver)}")
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])
    check("criteria demand formal proof / zero-approximation numeric check",
          "Formal proof" in criteria and "zero approximation" in criteria, criteria[:60])
    text = (statement + " " + criteria).lower()
    hits = [t for t in PINNING_TERMS if re.search(rf"\b{re.escape(t)}\b", text)]
    check("statement+criteria name no pinning term", hits == [], f"hits={hits}")
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("source URL is the DOI", src_url == f"https://doi.org/{DOI}", src_url)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---
    print("--- SYNTHETIC fixtures (exact fractions; no claim about the paper) ---")
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(7, 10) >= Fraction(1, 2))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))

    # Target-blindness: the literal criteria name no target, so a proof
    # of an unrelated lemma and a proof of the (unnamed) intended
    # target both satisfy the literal text identically.
    def literal_criteria_verdict(proof_target):
        # Criteria text names no target at all: any nonempty proof
        # target passes the literal reading; no proof fails.
        return proof_target is not None

    check("SYNTHETIC unrelated-lemma proof passes literal criteria (target-blind)",
          literal_criteria_verdict("unrelated-lemma"))
    check("SYNTHETIC intended-target proof passes literal criteria identically",
          literal_criteria_verdict("intended-target"))
    check("SYNTHETIC no-proof control fails literal criteria",
          not literal_criteria_verdict(None))

    # Weighting rank flip: X=(9,1), Y=(5,5) on two unstated components.
    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    X, Y = (9, 1), (5, 5)
    check("SYNTHETIC weights (9,1): X=82 > Y=50", weighted(X, (9, 1)) == 82 and weighted(Y, (9, 1)) == 50)
    check("SYNTHETIC weights (1,9): X=18 < Y=50 (rank flip)",
          weighted(X, (1, 9)) == 18 and weighted(Y, (1, 9)) == 50)
    return all(CHECKS)


def main():
    if "--offline" in sys.argv:
        ok = offline_check()
    else:
        ok = live_check()
    passed = sum(CHECKS)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{len(CHECKS)} checks)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
