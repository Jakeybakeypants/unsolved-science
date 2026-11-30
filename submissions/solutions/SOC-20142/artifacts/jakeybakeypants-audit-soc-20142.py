#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20142 (stdlib only, deterministic).

Live mode: verify source identity via Crossref + OpenAlex for
DOI 10.1177/0170840614563742 ("Tackling Grand Challenges Pragmatically:
Robust Action Revisited", 2015).

--offline: exact catalog checks (tier3_hybrid_lab, lab-confirmation
criterion, no hypothesis/metric/dataset/protocol/population named,
verifier pending) plus a labeled SYNTHETIC fixture with exact fractions
proving the same study passes under one unstated reading of the
criterion and fails under another. No network in --offline mode.
Synthetic fixtures illustrate the grading gap only; they test no
organizational theory.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/0170840614563742"
EXPECTED_TITLE = "Tackling Grand Challenges Pragmatically: Robust Action Revisited"
EXPECTED_YEAR = 2015
PROBLEM_ID = "SOC-20142"


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "muse-unsolved-science/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    ok = True
    cr = fetch_json("https://api.crossref.org/works/10.1177%2F0170840614563742")
    msg = cr["message"]
    cr_title = (msg.get("title") or [""])[0]
    cr_year = None
    for key in ("published-print", "published-online", "published"):
        if key in msg:
            cr_year = msg[key]["date-parts"][0][0]
            break
    print(f"Crossref title: {cr_title!r}, year: {cr_year}")
    c1 = cr_title == EXPECTED_TITLE
    c2 = cr_year == EXPECTED_YEAR
    print(f"  title match: {'PASS' if c1 else 'FAIL'}; year == 2015: {'PASS' if c2 else 'FAIL'}")
    ok = ok and c1 and c2

    oa = fetch_json("https://api.openalex.org/works/https://doi.org/10.1177/0170840614563742")
    oa_title = oa.get("title", "")
    oa_year = oa.get("publication_year")
    print(f"OpenAlex title: {oa_title!r}, year: {oa_year}")
    c3 = oa_title == EXPECTED_TITLE
    c4 = oa_year == EXPECTED_YEAR
    c5 = oa_title == cr_title
    print(f"  title match: {'PASS' if c3 else 'FAIL'}; year == 2015: {'PASS' if c4 else 'FAIL'}; titles agree: {'PASS' if c5 else 'FAIL'}")
    ok = ok and c3 and c4 and c5
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def find_catalog_entry():
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "social-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if isinstance(it, dict) and it.get("id") == PROBLEM_ID:
                    return it
            raise SystemExit(f"{PROBLEM_ID} not found in {shard}")
    raise SystemExit("catalog shard web/data/shards/social-sciences.json not found above artifact")


def offline_checks():
    ok = True
    entry = find_catalog_entry()
    ver = entry.get("verification", {})
    statement = entry.get("statement", "")
    criteria = ver.get("criteria", "")
    text = (statement + " " + criteria).lower()

    checks = []
    checks.append(("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab"))
    checks.append(("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review"))
    checks.append(("criteria mention lab confirmation", "lab confirmation" in criteria.lower()))
    checks.append(("verifier pending (verifiers/pending/soc-20142)", ver.get("verifier_repo") == "verifiers/pending/soc-20142"))
    checks.append(("status open", entry.get("status") == "open"))
    checks.append(("publication_year 2015", entry.get("publication_year") == 2015))
    absent_terms = ["hypothesis", "metric", "dataset", "protocol", "population",
                    "intervention", "sample size", "threshold", "effect size"]
    for term in absent_terms:
        checks.append((f"statement+criteria name no '{term}'", term not in text))
    # No pinning keys in entry/verification beyond the generic fields.
    pinning = [k for k in list(entry.keys()) + list(ver.keys())
               if k in ("hypothesis", "metric", "dataset", "protocol", "population", "threshold")]
    checks.append(("no pinning keys in entry/verification", pinning == []))

    for label, passed in checks:
        print(f"{label}: {'PASS' if passed else 'FAIL'}")
        ok = ok and passed

    # --- SYNTHETIC fixture (labeled synthetic; tests no theory) ---
    # One fixed study S with exact scores. The criterion's second stage is
    # "experimental lab confirmation OR expert review" with no stated
    # threshold, population, or protocol, so two reasonable readings exist:
    #   Reading A (expert-review suffices, screening bar 3/5)
    #   Reading B (lab confirmation required, replication bar 4/5)
    screening = Fraction(7, 10)      # in-silico/analytical screening score
    replication = Fraction(13, 20)   # lab replication rate
    bar_a = Fraction(3, 5)
    bar_b = Fraction(4, 5)
    pass_a = screening >= bar_a  # expert review present, no lab bar stated
    pass_b = replication >= bar_b  # 13/20 = 0.65 < 0.80
    print(f"SYNTHETIC study S: screening={screening}, replication={replication}")
    print(f"  Reading A (bar {bar_a}): pass={pass_a} (expected True)")
    print(f"  Reading B (bar {bar_b}): pass={pass_b} (expected False)")
    flip = (pass_a is True) and (pass_b is False)
    print(f"  same study, opposite verdicts: {'PASS' if flip else 'FAIL'}")
    ok = ok and flip

    # Control: empty study fails under both readings.
    empty_a = Fraction(0, 1) >= bar_a
    empty_b = Fraction(0, 1) >= bar_b
    control = (empty_a is False) and (empty_b is False)
    print(f"  control (no evidence) fails both: {'PASS' if control else 'FAIL'}")
    ok = ok and control

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    if "--offline" in sys.argv[1:]:
        sys.exit(offline_checks())
    sys.exit(live_checks())
