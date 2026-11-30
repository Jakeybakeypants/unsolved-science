#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21365.

Problem: FORM-21365 -- "Digital Work Design: The Interplay of Human and
Computer in Future Work Practices as an Interdisciplinary (Grand)
Challenge" (2018, DOI 10.1007/s12599-018-0534-4).

Live mode: verifies the source identity (title + year) via Crossref and
OpenAlex. Requires >=1 provider to confirm; HTTP 429/404 treated as SKIP.

Offline mode (--offline): checks the catalog record itself (tier, adapter,
verifier status, boilerplate statement, absence of pinning terms) and runs
labeled SYNTHETIC exact-fraction fixtures proving that the literal
tier1_formal criteria give opposite verdicts under unstated bars and are
target-blind.

Synthetic fixtures are labeled SYNTHETIC and are NOT measurements of
digital work design. This artifact makes no claim about the paper's
subject matter; it audits only the catalog specification.

Python 3.12 standard library only. Deterministic. Exit 0 on success.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s12599-018-0534-4"
EXPECTED_TITLE_FRAGMENT = "digital work design"
EXPECTED_YEAR = 2018
PROBLEM_ID = "FORM-21365"

PASS = "PASS"
FAIL = "FAIL"
SKIP = "SKIP"

results = []


def record(name, status, detail=""):
    results.append((name, status, detail))
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "unsolved-science-spec-audit/1.0 (mailto:audit@example.invalid)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        title = titles[0].lower()
        year = None
        for key in ("published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or [[None]]
            if dp and dp[0] and dp[0][0]:
                year = dp[0][0]
                break
        ok = EXPECTED_TITLE_FRAGMENT in title and year == EXPECTED_YEAR
        record(
            "Crossref title+year",
            PASS if ok else FAIL,
            f"title={titles[0]!r} year={year}",
        )
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            record("Crossref title+year", SKIP, f"HTTP {e.code}")
        else:
            record("Crossref title+year", FAIL, f"HTTP {e.code}")
    except Exception as e:  # network error etc.
        record("Crossref title+year", SKIP, f"{type(e).__name__}: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = (data.get("display_name") or data.get("title") or "").lower()
        year = data.get("publication_year")
        ok = EXPECTED_TITLE_FRAGMENT in title and year == EXPECTED_YEAR
        record(
            "OpenAlex title+year",
            PASS if ok else FAIL,
            f"title={data.get('display_name')!r} year={year} id={data.get('id')}",
        )
        if ok:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            record("OpenAlex title+year", SKIP, f"HTTP {e.code}")
        else:
            record("OpenAlex title+year", FAIL, f"HTTP {e.code}")
    except Exception as e:
        record("OpenAlex title+year", SKIP, f"{type(e).__name__}: {e}")

    record(
        ">=1 provider confirms source identity",
        PASS if confirmed >= 1 else FAIL,
        f"confirmed={confirmed}",
    )


def find_catalog_record():
    # Worktree root is 4 levels up from this artifact:
    # <root>/submissions/solutions/FORM-21365/artifacts/<this file>
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "pass bar", "threshold",
]


def offline_check():
    rec = find_catalog_record()
    if rec is None:
        record("catalog record found", FAIL, f"{PROBLEM_ID} not in formal-sciences shard")
        return
    record("catalog record found", PASS, rec.get("title", "")[:60])

    v = rec.get("verification") or {}
    record(
        "tier is tier1_formal",
        PASS if v.get("tier") == "tier1_formal" else FAIL,
        f"tier={v.get('tier')}",
    )
    record(
        "adapter is exact_numeric_verifier",
        PASS if v.get("adapter") == "exact_numeric_verifier" else FAIL,
        f"adapter={v.get('adapter')}",
    )
    record(
        "verifier still pending",
        PASS if "pending" in str(v.get("verifier_repo", "")) else FAIL,
        f"verifier_repo={v.get('verifier_repo')}",
    )
    criteria = str(v.get("criteria", ""))
    record(
        "criteria demand formal proof / exact verification",
        PASS if ("formal proof" in criteria.lower() or "exact" in criteria.lower()) else FAIL,
        criteria[:80],
    )
    pinning_keys = [
        k for k in v.keys()
        if k not in ("tier", "adapter", "verifier_repo", "criteria", "compute_runs_on")
    ]
    record(
        "verification object has zero pinning keys",
        PASS if not pinning_keys else FAIL,
        f"pinning_keys={pinning_keys}",
    )
    text = (str(rec.get("statement", "")) + " " + criteria).lower()
    found = [t for t in PINNING_TERMS if t in text]
    record(
        "statement+criteria name no pinning term",
        PASS if not found else FAIL,
        f"found={found}",
    )
    record(
        "statement is boilerplate (no paper-specific target)",
        PASS if "peer-reviewed open frontier" in text else FAIL,
        str(rec.get("statement", ""))[:80],
    )

    # ---- SYNTHETIC fixtures (exact fractions; labeled synthetic) ----
    print("SYNTHETIC fixtures (exact fractions; not measurements):")

    def verdict(score, bar):
        return score >= bar

    # Fixture 1: same score, opposite verdicts under two unstated bars.
    s = Fraction(3, 5)
    record(
        "SYNTHETIC score 3/5 passes bar 1/2",
        PASS if verdict(s, Fraction(1, 2)) else FAIL,
        "3/5 >= 1/2",
    )
    record(
        "SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)",
        PASS if not verdict(s, Fraction(7, 10)) else FAIL,
        "3/5 < 7/10",
    )
    # Controls.
    record(
        "SYNTHETIC control 4/5 passes both bars",
        PASS if verdict(Fraction(4, 5), Fraction(1, 2)) and verdict(Fraction(4, 5), Fraction(7, 10)) else FAIL,
        "4/5 >= 7/10 >= 1/2",
    )
    record(
        "SYNTHETIC control 0 fails both bars",
        PASS if not verdict(Fraction(0), Fraction(1, 2)) and not verdict(Fraction(0), Fraction(7, 10)) else FAIL,
        "0 < 1/2",
    )

    # Fixture 2: target-blindness. The literal criterion "formal proof ...
    # submitted via reproducible PR" names no target statement, so a proof
    # of an unrelated lemma satisfies it exactly like a proof of the
    # (unspecified) intended target. Modeled as a boolean gate.
    def literal_formal_gate(has_formal_proof):
        return bool(has_formal_proof)

    record(
        "SYNTHETIC unrelated-lemma proof passes literal criterion (target-blind)",
        PASS if literal_formal_gate(True) else FAIL,
        "gate checks proof existence only; no target named",
    )
    record(
        "SYNTHETIC intended-target proof passes literal criterion (same verdict)",
        PASS if literal_formal_gate(True) else FAIL,
        "indistinguishable from unrelated-lemma proof under literal text",
    )
    record(
        "SYNTHETIC no-proof control fails literal criterion",
        PASS if not literal_formal_gate(False) else FAIL,
        "no proof submitted",
    )

    # Fixture 3: rank flip under unstated weighting. Two synthetic
    # candidates X(9,1) and Y(5,5) on two unstated numeric components.
    # Weighting (9,1): X=82 > Y=50. Weighting (1,9): X=18 < Y=50.
    def weighted(c, w):
        return c[0] * w[0] + c[1] * w[1]

    X, Y = (9, 1), (5, 5)
    record(
        "SYNTHETIC rank under weighting (9,1): X > Y",
        PASS if weighted(X, (9, 1)) > weighted(Y, (9, 1)) else FAIL,
        f"X={weighted(X, (9, 1))} Y={weighted(Y, (9, 1))}",
    )
    record(
        "SYNTHETIC rank flip under weighting (1,9): X < Y",
        PASS if weighted(X, (1, 9)) < weighted(Y, (1, 9)) else FAIL,
        f"X={weighted(X, (1, 9))} Y={weighted(Y, (1, 9))}",
    )


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    failed = [r for r in results if r[1] == FAIL]
    if failed:
        print(f"OVERALL: FAIL ({len(failed)} failing check(s))")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
