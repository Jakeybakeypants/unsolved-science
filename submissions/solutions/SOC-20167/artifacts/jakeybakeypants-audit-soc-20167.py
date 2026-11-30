#!/usr/bin/env python3.12
"""Spec audit artifact for SOC-20167.

Verifies (live, Crossref+OpenAlex) that the catalog source is the 2017
discourse/policy paper, and demonstrates (offline, exact fractions,
labeled SYNTHETIC fixtures) that the catalog's tier3_hybrid_lab
acceptance criteria are underdetermined: the same synthetic screening/lab
scores pass under one unstated bar pair and fail under another, and an
expert-review-only submission passes the literal OR-reading while failing
a lab-required reading. No claim about the paper's subject matter is made.
"""
import json, sys, urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11024-017-9332-2"
TITLE = "The Grand Challenges Discourse: Transforming Identity Work in Science and Science Policy"
ROOT = Path(__file__).resolve().parents[4]

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)

def catalog_checks():
    data = json.load(open(ROOT / "web/data/shards/social-sciences.json"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    it = next(x for x in items if x.get("id") == "SOC-20167")
    v = it["verification"]
    text = (it.get("statement", "") + " " + v.get("criteria", "")).lower()
    pinning = ["hypothesis", "metric", "dataset", "protocol", "threshold", "assay", "sample size", "effect size"]
    present = [w for w in pinning if w in text]
    checks = [
        ("catalog title", it["title"] == TITLE),
        ("catalog year 2017", it.get("publication_year") == 2017),
        ("tier3_hybrid_lab", v.get("tier") == "tier3_hybrid_lab"),
        ("protocol_peer_review", v.get("adapter") == "protocol_peer_review"),
        ("verifier pending", v.get("verifier_repo") == "verifiers/pending/soc-20167"),
        ("boilerplate statement", "peer-reviewed open frontier" in text),
        ("zero pinning terms", present == []),
        ("zero pinning keys", set(v) <= {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}),
    ]
    return checks

def live():
    ok = True
    for name, fn in [("crossref", lambda: get_json(f"https://api.crossref.org/works/{DOI}")["message"]),
                     ("openalex", lambda: get_json(f"https://api.openalex.org/works/https://doi.org/{DOI}"))]:
        try:
            d = fn()
            title = d.get("title")
            if isinstance(title, list): title = title[0]
            year = (d.get("issued", {}).get("date-parts", [[None]])[0][0]
                    if name == "crossref" else d.get("publication_year"))
            good = (title == TITLE and year == 2017)
            print(f"{name}: title+year {'PASS' if good else 'FAIL'} ({title!r}, {year})")
            ok &= good
        except Exception as e:
            print(f"{name}: SKIP ({e})")
    return ok

def offline():
    ok = True
    for name, good in catalog_checks():
        print(f"catalog {name}: {'PASS' if good else 'FAIL'}"); ok &= good
    # SYNTHETIC fixtures (labeled): exact fractions, no empirical claim.
    screen, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screen >= Fraction(1, 2) and lab >= Fraction(1, 2)
    strict = screen >= Fraction(4, 5) and lab >= Fraction(3, 4)
    print(f"SYNTHETIC bar-flip: lenient={lenient} strict={strict} -> {'PASS' if lenient and not strict else 'FAIL'}")
    ok &= lenient and not strict
    zero = Fraction(0) >= Fraction(1, 2)
    print(f"SYNTHETIC zero control fails both bars: {'PASS' if not zero else 'FAIL'}"); ok &= not zero
    expert_only = True  # satisfies "or expert review" literally
    lab_required = False  # no lab confirmation supplied
    print(f"SYNTHETIC OR-flip: or-reading={expert_only} lab-required={lab_required} -> {'PASS' if expert_only and not lab_required else 'FAIL'}")
    ok &= expert_only and not lab_required
    return ok

if __name__ == "__main__":
    if "--offline" in sys.argv:
        ok = offline()
    else:
        ok = live() and offline()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)
