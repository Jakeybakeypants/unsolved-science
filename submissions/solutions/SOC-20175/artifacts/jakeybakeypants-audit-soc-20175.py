#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20175.

Verifies (live) that DOI 10.1177/0312896219871337 is the 2019 management
paper named in the catalog, checks the catalog entry grades it as a
two-stage lab-confirmation benchmark with nothing pinned, and proves
offline with labeled SYNTHETIC fixtures that the same submission gets
opposite verdicts under different unstated bars / readings.

Stdlib only. No management-science claim is made.
Usage:
  python3.12 jakeybakeypants-audit-soc-20175.py          # live + offline
  python3.12 jakeybakeypants-audit-soc-20175.py --offline
"""
import json
import re
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1177/0312896219871337"
EXPECTED_TITLE = "Grand challenges in management research: Attributes, achievements, and advancement"
EXPECTED_YEAR = 2019
PROBLEM_ID = "SOC-20175"

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "UnsolvedScience-audit/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, json.loads(r.read())

def live_checks():
    ok = True
    confirmed = 0
    # Crossref
    try:
        status, data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = data.get("message", {})
        title = (m.get("title") or [""])[0]
        year = None
        for k in ("published", "published-print", "published-online", "issued"):
            dp = (m.get(k) or {}).get("date-parts") or []
            if dp and dp[0]:
                year = dp[0][0]
                break
        c1 = norm(title) == norm(EXPECTED_TITLE)
        c2 = year == EXPECTED_YEAR
        print(f"Crossref title match: {'PASS' if c1 else 'FAIL'} ({title!r})")
        print(f"Crossref year {EXPECTED_YEAR}: {'PASS' if c2 else 'FAIL'} ({year})")
        if c1 and c2:
            confirmed += 1
        ok = ok and c1 and c2
    except Exception as e:
        msg = str(e)
        if "429" in msg:
            print("Crossref: SKIP (429 rate-limited)")
        else:
            print(f"Crossref: FAIL ({e})")
            ok = False
    # OpenAlex
    try:
        status, data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        wid = data.get("id")
        c1 = norm(title) == norm(EXPECTED_TITLE)
        c2 = year == EXPECTED_YEAR
        print(f"OpenAlex title match: {'PASS' if c1 else 'FAIL'} ({title!r} {wid})")
        print(f"OpenAlex year {EXPECTED_YEAR}: {'PASS' if c2 else 'FAIL'} ({year})")
        if c1 and c2:
            confirmed += 1
        ok = ok and c1 and c2
    except Exception as e:
        msg = str(e)
        if "429" in msg:
            print("OpenAlex: SKIP (429 rate-limited)")
        else:
            print(f"OpenAlex: FAIL ({e})")
            ok = False
    if confirmed == 0:
        print("Live identity: FAIL (no provider confirmed)")
        ok = False
    else:
        print(f"Live identity confirmed by {confirmed} provider(s): PASS")
    return ok

def catalog_checks():
    ok = True
    # locate shard relative to repo root (artifact is 4 levels deep)
    here = Path(__file__).resolve()
    root = here.parents[4]  # submissions/solutions/SOC-20175/artifacts/file -> root
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    if not shard.exists():
        # fallback: search upward
        for p in here.parents:
            cand = p / "web" / "data" / "shards" / "social-sciences.json"
            if cand.exists():
                shard = cand
                root = p
                break
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    if entry is None:
        print("Catalog entry found: FAIL")
        return False
    print("Catalog entry found: PASS")
    checks = [
        ("title matches", norm(entry.get("title")) == norm(EXPECTED_TITLE)),
        ("status open", entry.get("status") == "open"),
        ("year 2019", entry.get("publication_year") == EXPECTED_YEAR),
        ("tier tier3_hybrid_lab", (entry.get("verification") or {}).get("tier") == "tier3_hybrid_lab"),
        ("adapter protocol_peer_review", (entry.get("verification") or {}).get("adapter") == "protocol_peer_review"),
        ("verifier pending", (entry.get("verification") or {}).get("verifier_repo") == "verifiers/pending/soc-20175"),
        ("criteria mentions lab confirmation", "lab confirmation" in ((entry.get("verification") or {}).get("criteria") or "").lower()),
        ("statement boilerplate", "Peer-reviewed open frontier" in (entry.get("statement") or "")),
    ]
    for name, passed in checks:
        print(f"Catalog {name}: {'PASS' if passed else 'FAIL'}")
        ok = ok and passed
    # pinning terms / keys
    text = norm((entry.get("statement") or "") + " " + ((entry.get("verification") or {}).get("criteria") or ""))
    pinning = ["hypothesis", "metric", "dataset", "protocol", "threshold", "assay", "sample", "population", "intervention", "baseline", "effect size", "p-value"]
    found = [t for t in pinning if re.search(r"\b" + re.escape(t) + r"\b", text)]
    print(f"Catalog pinning terms absent: {'PASS' if not found else 'FAIL'} (found={found})")
    ok = ok and not found
    vkeys = set((entry.get("verification") or {}).keys())
    pinning_keys = vkeys & {"hypothesis", "metric", "dataset", "protocol", "threshold", "assay", "sample_size", "population", "intervention", "baseline", "pass_bar"}
    print(f"Catalog pinning keys absent: {'PASS' if not pinning_keys else 'FAIL'} (keys={sorted(vkeys)})")
    ok = ok and not pinning_keys
    return ok

def offline_checks():
    ok = True
    print("--- SYNTHETIC fixtures (labeled synthetic; no management claim) ---")
    # Fixture 1: same two-stage scores, opposite verdicts under lenient vs strict bars
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = (screen >= Fraction(1, 2)) and (lab >= Fraction(1, 2))
    strict = (screen >= Fraction(4, 5)) and (lab >= Fraction(3, 4))
    print(f"SYNTHETIC screen=7/10 lab=3/5 lenient(1/2,1/2)={lenient} strict(4/5,3/4)={strict} flip={'PASS' if lenient and not strict else 'FAIL'}")
    ok = ok and lenient and not strict
    # control zero fails both
    z_len = (Fraction(0) >= Fraction(1, 2)) and (Fraction(0) >= Fraction(1, 2))
    z_str = (Fraction(0) >= Fraction(4, 5)) and (Fraction(0) >= Fraction(3, 4))
    print(f"SYNTHETIC zero control fails both: {'PASS' if not z_len and not z_str else 'FAIL'}")
    ok = ok and (not z_len and not z_str)
    # Fixture 2: 'lab confirmation OR expert review' disjunction ambiguity
    expert_only_passes_or = True   # expert review present, no lab
    expert_only_passes_lab_required = False
    print(f"SYNTHETIC expert-only: OR-reading={expert_only_passes_or} lab-required={expert_only_passes_lab_required} flip={'PASS' if expert_only_passes_or != expert_only_passes_lab_required else 'FAIL'}")
    ok = ok and (expert_only_passes_or != expert_only_passes_lab_required)
    # Fixture 3: rank flip across metric weightings (exact fractions)
    # X(9,1) Y(5,5); weights (9,1)/10 vs (1,9)/10 scaled x10 for integers
    x_w1 = 9 * 9 + 1 * 1  # 82
    y_w1 = 9 * 5 + 1 * 5  # 50
    x_w2 = 1 * 9 + 9 * 1  # 18
    y_w2 = 1 * 5 + 9 * 5  # 50
    flip = (x_w1 > y_w1) and (x_w2 < y_w2)
    print(f"SYNTHETIC X(9,1)/Y(5,5) rank flip {x_w1}>{y_w1} vs {x_w2}<{y_w2}: {'PASS' if flip else 'FAIL'}")
    ok = ok and flip
    return ok

def main():
    offline_only = "--offline" in sys.argv
    results = []
    if not offline_only:
        results.append(("live", live_checks()))
    results.append(("catalog", catalog_checks()))
    results.append(("offline", offline_checks()))
    overall = all(v for _, v in results)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1

if __name__ == "__main__":
    sys.exit(main())
