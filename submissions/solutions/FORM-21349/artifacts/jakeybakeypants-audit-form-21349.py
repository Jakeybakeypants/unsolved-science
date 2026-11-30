#!/usr/bin/env python3
"""Spec audit artifact for FORM-21349 (Unsolved Science).

Checks that the catalog entry for "Symbolic planning and control of robot
motion [Grand Challenges of Robotics]" (Belta et al., 2007,
DOI 10.1109/mra.2007.339624) is graded as a formal-proof target
(tier1_formal / exact_numeric_verifier) while naming no theorem,
definition, dataset, metric, or numeric target, with the verifier still
pending. All fixtures below are SYNTHETIC and prove nothing about
robotics; they only demonstrate that the stated criterion admits
opposite verdicts for the same submission.

Usage:
    python3 jakeybakeypants-audit-form-21349.py            # live source check + offline checks
    python3 jakeybakeypants-audit-form-21349.py --offline  # offline checks only
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1109/mra.2007.339624"
CATALOG_TITLE = "Symbolic planning and control of robot motion [Grand Challenges of Robotics]"
CATALOG_YEAR = 2007
SHARD = Path(__file__).resolve().parents[4] / "web/data/shards/formal-sciences.json"

PINNING_TERMS = [
    "theorem", "lemma", "definition", "dataset", "metric", "accuracy",
    "baseline", "hypothesis", "sample", "threshold", "numeric target",
    "state machine", "automaton", "trajectory", "specification",
]


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)


def live_check():
    ok = True
    confirmed = 0
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        title = (msg.get("title") or [""])[0]
        year = (msg.get("issued", {}).get("date-parts", [[None]])[0] or [None])[0]
        good = title == CATALOG_TITLE and year == CATALOG_YEAR
        print(f"[{'PASS' if good else 'FAIL'}] Crossref title/year: {title!r} {year}")
        ok &= good
        confirmed += good
    except Exception as exc:  # network/rate-limit: skip, require other provider
        print(f"[SKIP] Crossref unavailable: {exc}")
    try:
        work = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        good = work.get("title") == CATALOG_TITLE and work.get("publication_year") == CATALOG_YEAR
        print(f"[{'PASS' if good else 'FAIL'}] OpenAlex title/year: {work.get('title')!r} {work.get('publication_year')}")
        ok &= good
        confirmed += good
    except Exception as exc:
        print(f"[SKIP] OpenAlex unavailable: {exc}")
    if confirmed == 0:
        print("[FAIL] no provider confirmed the source identity")
        ok = False
    return ok


def load_entry():
    data = json.loads(SHARD.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == "FORM-21349":
            return it
    raise SystemExit("FORM-21349 not found in shard")


def offline_check():
    ok = True

    def check(label, cond):
        nonlocal ok
        print(f"[{'PASS' if cond else 'FAIL'}] {label}")
        ok &= bool(cond)

    entry = load_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement", "")
    criteria = ver.get("criteria", "")
    text = (statement + " " + criteria).lower()

    check("catalog title matches", entry.get("title") == CATALOG_TITLE)
    check("catalog year 2007", entry.get("publication_year") == 2007)
    check("status open", entry.get("status") == "open")
    check("tier1_formal", ver.get("tier") == "tier1_formal")
    check("exact_numeric_verifier adapter", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-21349")
    check("criteria demand formal proof", "Formal proof" in criteria)
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement)
    present = [t for t in PINNING_TERMS if t in text]
    check(f"no pinned theorem/definition/dataset/metric terms (found: {present})", not present)
    pinning_keys = {"theorem", "definition", "dataset", "metric", "numeric_target", "baseline", "seed"}
    check("verification object has no pinning keys", not (pinning_keys & set(ver.keys())))

    # SYNTHETIC fixtures (labeled synthetic; exact arithmetic; prove no robotics claim).
    # Fixture 1: same score passes a weak bar, fails a strong bar (opposite verdicts).
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes weak bar 1/2", score > Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails strong bar 7/10", not (score > Fraction(7, 10)))
    check("SYNTHETIC control 4/5 passes both bars", Fraction(4, 5) > Fraction(7, 10))

    # Fixture 2: target-blindness — an unrelated-lemma proof satisfies the literal
    # criterion ("a formal proof") exactly like an intended-target proof.
    def literal_criterion(has_proof):
        return bool(has_proof)

    check("SYNTHETIC unrelated-lemma proof passes literal criterion", literal_criterion(True))
    check("SYNTHETIC intended-target proof passes literal criterion", literal_criterion(True))
    check("SYNTHETIC no-proof control fails literal criterion", not literal_criterion(False))

    # Fixture 3: rank flip across metric weightings (exact integers).
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
    check("SYNTHETIC X beats Y under W1 (82>50)", dot(x, w1) == 82 and dot(y, w1) == 50 and dot(x, w1) > dot(y, w1))
    check("SYNTHETIC X loses to Y under W2 (18<50)", dot(x, w2) == 18 and dot(y, w2) == 50 and dot(x, w2) < dot(y, w2))

    return ok


def main():
    offline_only = "--offline" in sys.argv
    ok = True
    if not offline_only:
        ok &= live_check()
    ok &= offline_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
