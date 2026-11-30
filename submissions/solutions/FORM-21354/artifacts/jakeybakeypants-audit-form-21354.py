#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21354.

FORM-21354 catalogs "The grand challenge of computer Go: Monte Carlo tree
search and extensions" (Gelly et al., 2012; DOI 10.1145/2093548.2093574),
a survey/challenge paper on Monte Carlo tree search for computer Go. The
catalog grades it tier1_formal / exact_numeric_verifier demanding a Lean 4 /
Coq formal proof or zero-approximation numeric verification, but pins no
theorem, definition, dataset, metric, or baseline, and its verifier is
verifiers/pending/form-21354.

Modes:
  live (default): Crossref + OpenAlex identity checks for the DOI.
  --offline: exact catalog checks + labeled SYNTHETIC fixtures proving the
             acceptance criterion is target-blind and yields opposite
             verdicts under unstated bars. No computer-Go claim is made.

Python 3.12 standard library only. Exit 0 iff OVERALL: PASS.
"""

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1145/2093548.2093574"
EXPECTED_TITLE = "The grand challenge of computer Go: Monte Carlo tree search and extensions"
EXPECTED_YEAR = 2012
PROBLEM_ID = "FORM-21354"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        msg = http_json(f"https://api.crossref.org/works/{DOI.replace('/', '%2F')}")["message"]
        titles = msg.get("title") or [""]
        title = titles[0]
        year = None
        for key in ("published-print", "published-online", "published", "issued"):
            parts = (msg.get(key) or {}).get("date-parts") or []
            if parts and parts[0]:
                year = parts[0][0]
                break
        ok_title = EXPECTED_TITLE.lower().startswith(title.lower()) and title != ""
        check("crossref title prefix matches catalog title", ok_title, title)
        check("crossref year == 2012", year == EXPECTED_YEAR, str(year))
        if ok_title and year == EXPECTED_YEAR:
            confirmed += 1
    except Exception as exc:  # network/429 etc. -> SKIP, other provider may confirm
        print(f"SKIP: crossref ({exc})")
    # OpenAlex
    try:
        work = http_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = work.get("title") or ""
        year = work.get("publication_year")
        check("openalex title == catalog title", title == EXPECTED_TITLE, title)
        check("openalex year == 2012", year == EXPECTED_YEAR, str(year))
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
    except Exception as exc:
        print(f"SKIP: openalex ({exc})")
    check("at least one provider confirms identity", confirmed >= 1, f"{confirmed} provider(s)")


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if cand.exists():
            return cand
    return None


def offline_checks():
    shard = find_shard()
    check("catalog shard found", shard is not None, str(shard))
    if shard is None:
        return
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    check("catalog title matches", entry.get("title") == EXPECTED_TITLE, entry.get("title", ""))
    check("catalog year == 2012", entry.get("publication_year") == EXPECTED_YEAR)
    ver = entry.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/form-21354",
          str(ver.get("verifier_repo")))
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    check("statement is boilerplate", statement.startswith("Peer-reviewed open frontier"), statement[:60])
    check("criteria demand formal proof / zero approximation",
          "Formal proof" in criteria and "zero approximation" in criteria, criteria[:80])
    pinning_keys = {"theorem", "definition", "dataset", "metric", "baseline", "threshold",
                    "target", "board_size", "komi", "budget", "tolerance"}
    check("verification object has zero pinning keys",
          pinning_keys.isdisjoint(ver.keys()), ",".join(sorted(ver.keys())))
    pinning_terms = ["theorem", "lemma", "definition", "dataset", "metric", "baseline",
                     "accuracy", "hypothesis", "sample", "threshold", "board", "komi",
                     "elo", "win rate", "search budget", "playout", "regret", "bound"]
    text = (statement + " " + criteria).lower()
    hits = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name zero pinning terms", hits == [], ",".join(hits))

    # ---- SYNTHETIC fixtures (labeled synthetic; no computer-Go claim) ----
    # Fixture 1: one fixed score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    weak_bar, strong_bar = Fraction(1, 2), Fraction(7, 10)
    control = Fraction(4, 5)
    check("SYNTHETIC score 3/5 passes weak bar 1/2", score >= weak_bar)
    check("SYNTHETIC score 3/5 fails strong bar 7/10 (opposite verdict)", score < strong_bar)
    check("SYNTHETIC control 4/5 passes both bars", control >= weak_bar and control >= strong_bar)

    # Fixture 2: the literal criterion is target-blind — any formal proof
    # "passes" it, whether it proves an intended target or an unrelated lemma.
    def literal_criterion(proof_of):
        return proof_of is not None  # "a formal proof was submitted"

    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_criterion("intended target"))
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_criterion("unrelated lemma"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion(None))

    # Fixture 3: rank flip across unstated metric weightings.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    dot = lambda a, w: a[0] * w[0] + a[1] * w[1]
    check("SYNTHETIC X beats Y under weighting (9,1): 82 > 50", dot(x, w1) == 82 and dot(y, w1) == 50)
    check("SYNTHETIC X loses to Y under weighting (1,9): 18 < 50 (rank flip)",
          dot(x, w2) == 18 and dot(y, w2) == 50)


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
    ok = all(passed for _, passed, _ in results) and len(results) > 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
