#!/usr/bin/env python3.12
"""Spec-audit artifact for SOC-20318 (Jakeybakeypants).

Catalog entry: "The Grand Challenge for Psychoanalysis ? and
Neuropsychoanalysis: Taking on the Game" (Frontiers in Psychology, 2011),
DOI 10.3389/fpsyg.2011.00220, by Ariane Bazan (credited as source author).
This artifact verifies bibliographic identity only (live Crossref/OpenAlex
title/year agreement) and, offline, demonstrates that the catalog statement
and criteria name no testable hypothesis, variable, metric, dataset/cohort,
falsification criterion, or protocol, even though the tier claims
tier3_hybrid_lab with protocol_peer_review. A clearly labeled SYNTHETIC
boolean fixture shows two unrelated lab claims both pass as written while a
no-evidence control fails. Synthetic fixtures prove criterion failure only;
they claim no clinical result. Standard library only, deterministic.
"""

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

DOI = "10.3389/fpsyg.2011.00220"
CROSSREF_URL = "https://api.crossref.org/works/10.3389/fpsyg.2011.00220"
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/10.3389/fpsyg.2011.00220"
CATALOG_TITLE = "The Grand Challenge for Psychoanalysis ? and Neuropsychoanalysis: Taking on the Game"
CATALOG_YEAR = 2011

REQUIRED_OFFLINE_TOKENS = ["hypothesis", "variable", "metric", "dataset", "falsif", "protocol"]

def normalize(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Muse audit (Jakeybakeypants)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    failures = []

    def check(name, ok, detail=""):
        print(("PASS " if ok else "FAIL ") + name + (f": {detail}" if detail else ""))
        if not ok:
            failures.append(name)

    # --- Live bibliographic identity (skipped offline) ---
    if not args.offline:
        try:
            cr = fetch_json(CROSSREF_URL)
            msg = cr.get("message", {})
            cr_title = (msg.get("title") or [""])[0]
            cr_year = (((msg.get("issued") or {}).get("date-parts") or [[None]])[0] or [None])[0]
            print(f"Crossref title: {cr_title!r} year: {cr_year}")
            check("crossref_title_matches", normalize(cr_title) == normalize(CATALOG_TITLE), f"normalized core match for {cr_title!r}")
            check("crossref_year_matches", cr_year == CATALOG_YEAR, f"{cr_year} vs {CATALOG_YEAR}")
        except Exception as exc:
            check("crossref_reachable", False, repr(exc))
        try:
            oa = fetch_json(OPENALEX_URL)
            oa_title = oa.get("title") or oa.get("display_name") or ""
            oa_year = oa.get("publication_year")
            print(f"OpenAlex title: {oa_title!r} year: {oa_year}")
            check("openalex_title_matches", normalize(oa_title) == normalize(CATALOG_TITLE), f"normalized core match for {oa_title!r}")
            check("openalex_year_matches", oa_year == CATALOG_YEAR, f"{oa_year} vs {CATALOG_YEAR}")
        except Exception as exc:
            check("openalex_reachable", False, repr(exc))

    # --- Offline catalog checks (always run) ---
    here = Path(__file__).resolve()
    shard = here.parents[4] / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((e for e in items if e.get("id") == "SOC-20318"), None)
    check("catalog_entry_found", entry is not None)
    if entry is not None:
        ver = entry.get("verification", {})
        check("tier_is_tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
        check("adapter_is_protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
        check("verifier_is_pending", ver.get("verifier_repo") == "verifiers/pending/soc-20318", str(ver.get("verifier_repo")))
        text = (entry.get("statement", "") + " " + ver.get("criteria", "")).lower()
        for token in REQUIRED_OFFLINE_TOKENS:
            check(f"absent_{token}", token not in text, "absent as written (the gap)" if token not in text else "present")
        missing = [t for t in REQUIRED_OFFLINE_TOKENS if t not in text]
        check("all_six_elements_absent", len(missing) == 6, f"missing={missing}")

    # --- SYNTHETIC fixture (labeled; proves criterion failure only) ---
    # As written, the criteria accept any "lab confirmation or expert review"
    # touching the topic, with no named hypothesis/metric/falsifier. Model
    # that as: pass iff (has_lab_finding or has_expert_review).
    def passes_as_written(claim):
        return bool(claim.get("has_lab_finding") or claim.get("has_expert_review"))

    claim_a = {"label": "SYNTHETIC-A unrelated lab finding", "has_lab_finding": True, "has_expert_review": False}
    claim_b = {"label": "SYNTHETIC-B unrelated expert endorsement", "has_lab_finding": False, "has_expert_review": True}
    control = {"label": "SYNTHETIC-CONTROL no evidence", "has_lab_finding": False, "has_expert_review": False}
    check("synthetic_a_passes_as_written", passes_as_written(claim_a) is True)
    check("synthetic_b_passes_as_written", passes_as_written(claim_b) is True)
    check("synthetic_control_fails_as_written", passes_as_written(control) is False)

    if failures:
        print("OVERALL FAIL")
        return 1
    print("OVERALL PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
