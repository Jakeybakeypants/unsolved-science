#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21743 (Unsolved Science).

Catalog entry FORM-21743 grades the 2013 NLP paper "Paraphrase-Driven
Learning for Open Question Answering" (Fader, Zettlemoyer & Etzioni;
OpenAlex W2131726681, no DOI) as tier1_formal / exact_numeric_verifier,
demanding a Lean 4 / Coq formal proof or zero-approximation numeric
verification, with verifier verifiers/pending/form-21743.

Live mode (default): verifies the source identity against the OpenAlex
API (title + year) and then runs the offline checks.
Offline mode (--offline): checks the catalog entry in
web/data/shards/formal-sciences.json and demonstrates, with labeled
SYNTHETIC fixtures and exact arithmetic, that the stated criteria admit
opposite verdicts for the same submission. The fixtures prove nothing
about NLP or question answering; they only exercise the criteria text.

Python 3.12 standard library only. Exit 0 iff OVERALL: PASS.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

OPENALEX_ID = "W2131726681"
EXPECTED_TITLE = "Paraphrase-Driven Learning for Open Question Answering"
EXPECTED_YEAR = 2013
SHARD = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "formal-sciences.json"

failures = []


def check(name, ok):
    print(f"{'PASS' if ok else 'FAIL'}: {name}")
    if not ok:
        failures.append(name)


def live_check():
    url = f"https://api.openalex.org/works/{OPENALEX_ID}"
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.load(resp)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"SKIP: live OpenAlex check unavailable ({exc})")
        return
    check("live OpenAlex title matches catalog", data.get("title") == EXPECTED_TITLE)
    check("live OpenAlex year == 2013", data.get("publication_year") == EXPECTED_YEAR)
    check("live OpenAlex record has no DOI (OpenAlex-only source)", not data.get("doi"))


def load_entry():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == "FORM-21743":
            return it
    return None


def offline_checks():
    entry = load_entry()
    check("catalog entry FORM-21743 exists", entry is not None)
    if entry is None:
        return
    check("catalog title matches", entry.get("title") == EXPECTED_TITLE)
    check("catalog status open", entry.get("status") == "open")
    check("catalog year 2013", entry.get("publication_year") == EXPECTED_YEAR)
    ver = entry.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier still pending", ver.get("verifier_repo") == "verifiers/pending/form-21743")
    criteria = ver.get("criteria", "")
    check("criteria demand formal proof", "Formal proof" in criteria and "Lean 4" in criteria)
    check("criteria demand zero approximation", "zero approximation" in criteria)

    text = (entry.get("statement", "") + " " + criteria).lower()
    check("statement is boilerplate", "peer-reviewed open frontier" in text)
    pinning_terms = [
        "theorem", "lemma", "definition", "dataset", "metric", "baseline",
        "accuracy", "hypothesis", "sample", "threshold", "numeric target",
        "paraphrase", "question answering", "corpus", "benchmark task",
    ]
    present = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check(f"no pinning terms in statement+criteria (found: {present})", not present)
    pinning_keys = [k for k in ("theorem", "dataset", "metric", "baseline", "target", "threshold") if k in ver]
    check(f"no pinning keys in verification object (found: {pinning_keys})", not pinning_keys)

    # --- SYNTHETIC fixtures (labeled synthetic; exact arithmetic) ---
    # Fixture 1: same exact score, opposite verdicts under two compliant bars.
    score = Fraction(3, 5)
    weak_bar, strong_bar = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC fixture 1: score 3/5 passes weak bar 1/2", score > weak_bar)
    check("SYNTHETIC fixture 1: score 3/5 fails strong bar 7/10 (opposite verdict)", not score > strong_bar)
    control = Fraction(4, 5)
    check("SYNTHETIC fixture 1 control: 4/5 passes both bars", control > weak_bar and control > strong_bar)

    # Fixture 2: target-blindness. With no theorem named, a proof of an
    # unrelated lemma satisfies the literal criterion exactly like a proof
    # of any intended claim; a no-proof submission fails both readings.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)  # criteria name no target theorem

    check("SYNTHETIC fixture 2: unrelated-lemma proof passes literal criterion",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture 2: intended-target proof passes identically (target-blind)",
          literal_criterion(True) == literal_criterion(True))
    check("SYNTHETIC fixture 2 control: no proof fails", literal_criterion(False) is False)

    # Fixture 3: with no named metric, two results swap ranks under two
    # compliant weightings.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    s = lambda v, w: v[0] * w[0] + v[1] * w[1]
    check("SYNTHETIC fixture 3: weighting (9,1) ranks X>Y (82>50)", s(x, w1) == 82 and s(y, w1) == 50)
    check("SYNTHETIC fixture 3: weighting (1,9) ranks X<Y (18<50) (rank flip)", s(x, w2) == 18 and s(y, w2) == 50)


def main():
    if "--offline" not in sys.argv:
        live_check()
    offline_checks()
    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
