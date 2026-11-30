#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21178 (Unsolved Science).

Problem: PHYS-21178 "Open Questions on the Origin of Life at Anoxic
Geothermal Fields" (2012, DOI 10.1007/s11084-012-9315-0).

Claim audited: the catalog grades this open-questions review as
tier2_simulation / docker_benchmark whose criterion is to "objectively
beat the public baseline", yet the entry names no baseline, metric,
dataset, seed, or simulation task, and the verifier is pending. As
written, the same submission can pass or fail depending only on which
unnamed baseline/metric a reviewer imagines.

Modes:
  (default)  Live source check: Crossref + OpenAlex must agree on
             title, year 2012, and DOI. Prints OVERALL: PASS/FAIL.
  --offline  No network. Exact catalog-text checks plus two labeled
             SYNTHETIC fixtures (exact Fraction/integer arithmetic)
             proving baseline/metric choice alone flips the verdict.
             The fixtures are abstract score arithmetic only; they
             assert nothing about origin-of-life science.

Python 3.12 standard library only. Deterministic.
"""

import json
import sys
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/s11084-012-9315-0"
EXPECTED_TITLE = "Open Questions on the Origin of Life at Anoxic Geothermal Fields"
EXPECTED_YEAR = 2012
PROBLEM_ID = "PHYS-21178"


def norm_title(s):
    return " ".join((s or "").strip().lower().split())


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Muse/1.0 (Unsolved Science spec audit)", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    ok = True

    def report(label, passed, detail=""):
        nonlocal ok
        print(f"{'PASS' if passed else 'FAIL'}: {label}" + (f" -- {detail}" if detail else ""))
        ok = ok and passed

    # Crossref
    try:
        cr = fetch_json("https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe=""))
        msg = cr.get("message", {})
        titles = msg.get("title") or [""]
        cr_title = titles[0] if titles else ""
        parts = (msg.get("published") or {}).get("date-parts") or [[None]]
        cr_year = parts[0][0] if parts and parts[0] else None
        cr_doi = (msg.get("DOI") or "").lower()
        report("Crossref title matches catalog title", norm_title(cr_title) == norm_title(EXPECTED_TITLE), repr(cr_title))
        report("Crossref year == 2012", cr_year == EXPECTED_YEAR, repr(cr_year))
        report("Crossref DOI matches", cr_doi == DOI.lower(), repr(cr_doi))
    except Exception as exc:  # noqa: BLE001 - report, do not crash
        report("Crossref fetch", False, repr(exc))
        cr_title = ""

    # OpenAlex
    try:
        oa = fetch_json("https://api.openalex.org/works/https://doi.org/" + DOI)
        oa_title = oa.get("title") or ""
        oa_year = oa.get("publication_year")
        oa_doi = (oa.get("doi") or "").lower()
        report("OpenAlex title matches catalog title", norm_title(oa_title) == norm_title(EXPECTED_TITLE), repr(oa_title))
        report("OpenAlex year == 2012", oa_year == EXPECTED_YEAR, repr(oa_year))
        report("OpenAlex DOI matches", oa_doi == ("https://doi.org/" + DOI).lower(), repr(oa_doi))
        if cr_title:
            report("Crossref and OpenAlex titles agree", norm_title(cr_title) == norm_title(oa_title))
    except Exception as exc:  # noqa: BLE001
        report("OpenAlex fetch", False, repr(exc))

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def find_catalog_entry():
    """Locate PHYS-21178 in the physical-sciences shard (offline)."""
    here = Path(__file__).resolve()
    candidates = []
    for parent in [here.parent, *here.parents]:
        candidates.append(parent / "web" / "data" / "shards" / "physical-sciences.json")
    candidates.append(Path.cwd() / "web" / "data" / "shards" / "physical-sciences.json")
    for path in candidates:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item, path
    return None, None


def offline_checks():
    ok = True

    def report(label, passed, detail=""):
        nonlocal ok
        print(f"{'PASS' if passed else 'FAIL'}: {label}" + (f" -- {detail}" if detail else ""))
        ok = ok and passed

    entry, path = find_catalog_entry()
    report("catalog entry found", entry is not None, str(path) if path else "shard not found")
    if entry is None:
        print("OVERALL: FAIL")
        return 1

    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    report("catalog title matches source title", norm_title(entry.get("title")) == norm_title(EXPECTED_TITLE))
    report("status is open", entry.get("status") == "open", repr(entry.get("status")))
    report("tier is tier2_simulation", ver.get("tier") == "tier2_simulation", repr(ver.get("tier")))
    report("adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark", repr(ver.get("adapter")))
    report("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-21178", repr(ver.get("verifier_repo")))
    report("criteria require beating a public baseline",
           "public baseline" in criteria.lower() and "beating" in criteria.lower(), repr(criteria))

    # (a) No pinning keys: verification carries only tier/adapter/
    # verifier_repo/criteria/compute_runs_on -- no baseline, metric,
    # dataset, seed, or task field exists to pin the benchmark.
    allowed_keys = {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"}
    extra = set(ver.keys()) - allowed_keys
    pinning_keys = {"baseline", "metric", "dataset", "seed", "task", "benchmark", "threshold", "score"}
    report("no pinning keys in verification block", not (set(ver.keys()) & pinning_keys) and not extra,
           f"keys={sorted(ver.keys())}")

    # (b) Statement is boilerplate: it names no origin-of-life task
    # specifics (no geothermal-field system, chemistry, or quantity).
    specifics = ["anoxic", "geothermal", "hydrothermal", "vent", "prebiotic",
                 "ribose", "nucleotide", "amino acid", "ph ", "temperature",
                 "concentration", "yield", "rate constant"]
    found = [w for w in specifics if w in statement.lower()]
    report("statement names no concrete task specifics", not found, f"found={found}")

    # (c) Criteria name no metric/dataset/seed value: no digits at all
    # in criteria (a pinned seed/threshold/dataset version would need
    # at least one), and no dataset/metric identifiers.
    report("criteria contain no pinned numeric value", not any(ch.isdigit() for ch in criteria), repr(criteria))

    # --- SYNTHETIC fixtures (abstract scores; NOT origin-of-life science) ---
    print("SYNTHETIC fixtures below use invented scores only to test the criterion's logic.")

    # Fixture 1: one candidate, two plausible unnamed baselines.
    # Candidate 3/5 beats weak baseline 1/2, loses to strong baseline 7/10.
    cand = Fraction(3, 5)
    weak = Fraction(1, 2)
    strong = Fraction(7, 10)
    beats_weak = cand > weak
    beats_strong = cand > strong
    report("SYNTHETIC fixture 1: candidate 3/5 beats weak baseline 1/2", beats_weak is True)
    report("SYNTHETIC fixture 1: candidate 3/5 loses to strong baseline 7/10", beats_strong is False)
    report("SYNTHETIC fixture 1: verdict flips on baseline choice alone", beats_weak != beats_strong)

    # Fixture 2: two candidates, rank flips with metric weights.
    # X=(9,1), Y=(5,5). W1=(9,1): X=82 > Y=50. W2=(1,9): X=18 < Y=50.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    x1 = x[0] * w1[0] + x[1] * w1[1]
    y1 = y[0] * w1[0] + y[1] * w1[1]
    x2 = x[0] * w2[0] + x[1] * w2[1]
    y2 = y[0] * w2[0] + y[1] * w2[1]
    report("SYNTHETIC fixture 2: W1 ranks X above Y (82 > 50)", x1 == 82 and y1 == 50 and x1 > y1)
    report("SYNTHETIC fixture 2: W2 ranks Y above X (50 > 18)", x2 == 18 and y2 == 50 and y2 > x2)
    report("SYNTHETIC fixture 2: ranking flips on metric choice alone", (x1 > y1) != (x2 > y2))

    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return offline_checks()
    return live_checks()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
