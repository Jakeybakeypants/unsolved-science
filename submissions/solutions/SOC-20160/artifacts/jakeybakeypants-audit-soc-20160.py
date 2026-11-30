#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20160 (Unsolved Science).

Problem: "How does a Grand Challenge Become Displaced? Explaining the
Duality of Field Mobilization" (2017, DOI 10.5465/amj.2015.0890).

Catalog grading: tier3_hybrid_lab / protocol_peer_review, criteria
"Two-stage validation: reproducible in-silico / analytical screening
followed by experimental lab confirmation or expert review.",
verifier verifiers/pending/soc-20160.

Live mode (default): verifies bibliographic identity of the DOI via
Crossref and OpenAlex (stdlib urllib only).
Offline mode (--offline): exact catalog-text checks plus labeled
SYNTHETIC fixtures proving the stated criteria admit opposite
verdicts for the same submission. Synthetic fixtures make no claim
about field mobilization or organizational theory.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.5465/amj.2015.0890"
EXPECTED_TITLE_FRAGMENT = "Grand Challenge Become Displaced"
EXPECTED_YEAR = 2017
PROBLEM_ID = "SOC-20160"


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    ok_providers = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = data.get("title") or [""]
        title = titles[0]
        year = (data.get("issued", {}).get("date-parts", [[None]])[0][0])
        assert EXPECTED_TITLE_FRAGMENT.lower() in title.lower(), f"title mismatch: {title}"
        assert year == EXPECTED_YEAR, f"year mismatch: {year}"
        print(f"Crossref: title match, year {year} -- PASS")
        ok_providers += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("Crossref: rate-limited (429) -- SKIP")
        else:
            raise
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or ""
        year = data.get("publication_year")
        assert EXPECTED_TITLE_FRAGMENT.lower() in title.lower(), f"title mismatch: {title}"
        assert year == EXPECTED_YEAR, f"year mismatch: {year}"
        print(f"OpenAlex: title match, year {year} -- PASS")
        ok_providers += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("OpenAlex: rate-limited (429) -- SKIP")
        else:
            raise
    assert ok_providers >= 1, "no provider confirmed identity"
    print("OVERALL: PASS")
    return 0


def find_shard():
    here = Path(__file__).resolve()
    for parent in here.parents:
        candidate = parent / "web" / "data" / "shards" / "social-sciences.json"
        if candidate.exists():
            return candidate
    raise FileNotFoundError("social-sciences.json shard not found")


def offline_check():
    shard = json.loads(find_shard().read_text())
    items = shard if isinstance(shard, list) else shard.get("problems", shard.get("items", []))
    entry = next(it for it in items if it.get("id") == PROBLEM_ID)
    assert EXPECTED_TITLE_FRAGMENT in entry["title"], "title mismatch"
    assert entry.get("publication_year") == EXPECTED_YEAR, "year mismatch"
    assert entry.get("status") == "open", "status not open"
    v = entry.get("verification") or {}
    assert v.get("tier") == "tier3_hybrid_lab", "tier mismatch"
    assert v.get("adapter") == "protocol_peer_review", "adapter mismatch"
    assert v.get("verifier_repo") == "verifiers/pending/soc-20160", "verifier not pending"
    criteria = v.get("criteria") or ""
    assert "experimental lab confirmation" in criteria, "criteria missing lab confirmation"
    assert "or expert review" in criteria, "criteria missing expert-review disjunction"
    statement = entry.get("statement") or ""
    assert statement.startswith("Peer-reviewed open frontier"), "statement not boilerplate"
    text = (statement + " " + criteria).lower()
    pinning_terms = ["hypothesis", "population", "intervention", "metric", "dataset",
                     "protocol", "threshold", "assay", "mobilization", "displaced",
                     "effect size", "sample size", "p-value"]
    for term in pinning_terms:
        assert not re.search(r"\b" + re.escape(term) + r"\b", text), f"pinning term present: {term}"
    print("Catalog checks: PASS (theory paper, tier3 lab criteria, pending verifier, zero pinned terms)")

    # SYNTHETIC fixture 1: same submission, opposite verdicts under two
    # compliant readings of the unstated bars (exact fractions).
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screening > Fraction(1, 2) and lab > Fraction(1, 2)
    strict = screening > Fraction(4, 5) and lab > Fraction(3, 4)
    assert lenient is True and strict is False, "fixture 1 failed"
    assert not (Fraction(0) > Fraction(1, 2)), "zero control failed"
    print("SYNTHETIC fixture 1: 7/10 + 3/5 passes lenient bars, fails strict bars -- PASS")

    # SYNTHETIC fixture 2: the "or expert review" disjunction.
    expert_only = {"expert_review": True, "lab_confirmation": False}
    or_reading = expert_only["expert_review"] or expert_only["lab_confirmation"]
    lab_required = expert_only["lab_confirmation"]
    assert or_reading is True and lab_required is False, "fixture 2 failed"
    print("SYNTHETIC fixture 2: expert-only passes OR-reading, fails lab-required reading -- PASS")

    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    if "--offline" in sys.argv:
        sys.exit(offline_check())
    sys.exit(live_check())
