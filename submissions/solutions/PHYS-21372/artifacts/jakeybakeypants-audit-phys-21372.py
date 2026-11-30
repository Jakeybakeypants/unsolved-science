#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21372.

Catalog entry PHYS-21372 grades "The Physics of Dark Matter and Dark Energy:
Current Evidence, Open Questions, and Future Perspectives" (2026; OpenAlex
W7203658713, no DOI) as tier1_formal / exact_numeric_verifier, demanding a
formal proof (Lean 4 / Coq) or exact verification with zero approximation,
but the entry names no theorem, definition, dataset, metric, or numeric
target, and its verifier is verifiers/pending/phys-21372.

Live mode: checks source identity via the OpenAlex API (title/year/type/DOI).
Offline mode (--offline): reads the catalog shard and runs exact rational
fixtures (labeled SYNTHETIC) showing the criterion is target-blind and yields
opposite verdicts under unstated bars. No dark-sector physics claim is made.

Python 3.12 standard library only. Deterministic.
"""

import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21372"
EXPECTED_TITLE = (
    "The Physics of Dark Matter and Dark Energy: Current Evidence, "
    "Open Questions, and Future Perspectives"
)
EXPECTED_YEAR = 2026
OPENALEX_ID = "W7203658713"
OPENALEX_API = f"https://api.openalex.org/works/{OPENALEX_ID}"

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)
    return ok


def live_checks():
    print("== Live source identity check (OpenAlex) ==")
    req = urllib.request.Request(OPENALEX_API, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except Exception as exc:  # noqa: BLE001
        check("OpenAlex fetch", False, repr(exc))
        return
    title = data.get("title") or ""
    year = data.get("publication_year")
    wtype = data.get("type") or ""
    doi = data.get("doi")
    check("OpenAlex title matches catalog title", title == EXPECTED_TITLE, title)
    check("OpenAlex publication year is 2026", year == EXPECTED_YEAR, str(year))
    check("OpenAlex record has no DOI (preprint)", doi is None, str(doi))
    check("OpenAlex work type is a review/preprint genre, not a theorem",
          wtype in {"preprint", "article", "review"}, wtype)


def load_catalog_entry():
    shard = Path(__file__).resolve().parents[4] / "web/data/shards/physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def offline_checks():
    print("== Offline catalog + exact fixture checks ==")
    entry = load_catalog_entry()
    check("catalog entry found", entry is not None)
    if entry is None:
        return
    check("catalog title matches", entry.get("title") == EXPECTED_TITLE)
    check("catalog status open", entry.get("status") == "open")
    check("catalog year 2026", entry.get("publication_year") == EXPECTED_YEAR)
    ver = entry.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-21372",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    check("criteria demand formal proof", "Formal proof" in criteria, criteria[:60])
    statement = entry.get("statement") or ""
    check("statement is boilerplate", statement.startswith("Peer-reviewed open frontier"))

    pinning_keys = {"theorem", "lemma", "definition", "dataset", "metric",
                    "baseline", "threshold", "hypothesis", "target", "value"}
    check("verification object has zero pinning keys",
          not (pinning_keys & set(ver.keys())), str(sorted(ver.keys())))

    text = (statement + " " + criteria).lower()
    terms = ["theorem", "lemma", "definition", "dataset", "metric", "baseline",
             "threshold", "hypothesis", "sample", "accuracy", "dark matter",
             "dark energy", "wimp", "axion", "sigma", "chi-squared", "likelihood",
             "redshift", "hubble", "omega"]
    found = [t for t in terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("statement+criteria name no pinning/physics terms", not found, str(found))

    # SYNTHETIC exact fixtures (labeled synthetic; no physics claim).
    # Fixture 1: same score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    weak_bar, strong_bar = Fraction(1, 2), Fraction(7, 10)
    control = Fraction(4, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2", score >= weak_bar)
    check("SYNTHETIC score 3/5 fails bar 7/10 (opposite verdict)", score < strong_bar)
    check("SYNTHETIC control 4/5 passes both bars", control >= weak_bar and control >= strong_bar)

    # Fixture 2: target-blindness -- an unrelated-lemma proof passes the literal
    # criterion exactly like an intended-target proof; no-proof control fails.
    def literal_criterion(has_proof):
        return has_proof  # criterion only asks for "a formal proof", target unnamed
    check("SYNTHETIC unrelated-lemma proof passes literal criterion", literal_criterion(True))
    check("SYNTHETIC intended-target proof passes identically", literal_criterion(True))
    check("SYNTHETIC no-proof control fails", not literal_criterion(False))

    # Fixture 3: rank flip across two unstated metric weightings.
    x, y = (9, 1), (5, 5)
    def wscore(p, w):
        return p[0] * w[0] + p[1] * w[1]
    check("SYNTHETIC X beats Y under weighting (9,1): 82>50", wscore(x, (9, 1)) > wscore(y, (9, 1)))
    check("SYNTHETIC X loses to Y under weighting (1,9): 18<50 (rank flip)",
          wscore(x, (1, 9)) < wscore(y, (1, 9)))


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
