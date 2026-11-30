#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21105 (Unsolved Science).

Problem: PHYS-21105 - "Stability and control of power systems with high
penetrations of inverter-based resources: An accessible review of current
knowledge and open questions" (2020, DOI 10.1016/j.solener.2020.05.053).

The catalog entry is graded tier2_simulation / docker_benchmark with criteria
"Reproducible simulation or fixed-seed benchmark container objectively beating
the public baseline.", but pins no dataset/split, metric, named baseline or
baseline value, model, tolerance/pass bar, or seed value; the verifier is
verifiers/pending/phys-21105. This artifact:

  * live mode (default): verifies the source identity (title + year) via the
    Crossref and OpenAlex APIs. At least one provider must confirm; HTTP
    429/404 from a provider is treated as SKIP, not failure.
  * --offline mode: checks the catalog record itself (read from
    web/data/shards/physical-sciences.json when present, else the embedded
    snapshot below) and demonstrates, with exact and clearly labeled
    SYNTHETIC fraction fixtures, that the literal criteria give opposite
    verdicts under unstated bars and that candidate rankings flip under
    unstated metric weightings.

The audit concerns only the catalog entry's acceptance criteria. It makes no
claim that the source review itself lacks testable claims. All fixtures are
synthetic illustrations of criteria ambiguity, not measurements.

Python 3.12 standard library only. Exit code 0 and "OVERALL: PASS" on success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/j.solener.2020.05.053"
EXPECTED_TITLE = (
    "Stability and control of power systems with high penetrations of "
    "inverter-based resources: An accessible review of current knowledge "
    "and open questions"
)
EXPECTED_YEAR = 2020

# Snapshot of the catalog record (web/data/shards/physical-sciences.json,
# upstream/main 82dd7ac), used as the offline reference and cross-checked
# against the shard file when it is present.
RECORD_SNAPSHOT = {
    "id": "PHYS-21105",
    "title": EXPECTED_TITLE,
    "publication_year": 2020,
    "spec_audit": "community_audit_needed",
    "statement": (
        "Peer-reviewed open frontier (2020, 162 citations) in Engineering "
        "\u203a Energy Systems & Power Engineering. Ready for anti-loophole "
        "formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier2_simulation",
        "adapter": "docker_benchmark",
        "verifier_repo": "verifiers/pending/phys-21105",
        "criteria": (
            "Reproducible simulation or fixed-seed benchmark container "
            "objectively beating the public baseline."
        ),
        "compute_runs_on": "contributor_local",
    },
}

PINNING_TERMS = [
    "dataset", "metric", "tolerance", "threshold", "pass bar", "split",
    "accuracy", "error rate", "test set", "validation set", "score",
    "objective function", "loss function",
]
SUBJECT_TERMS = ["inverter", "stability", "grid", "penetration", "renewable"]
PINNING_KEYS = {
    "dataset", "split", "metric", "baseline", "baseline_value", "model",
    "tolerance", "pass_bar", "threshold", "seed", "random_seed",
}

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok)))
    mark = "PASS" if ok else "FAIL"
    line = f"[{mark}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return ok


def normalize(text):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text.lower())).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_check():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(DOI, safe='')}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[]])[0]
            if parts:
                years.append(parts[0])
        title_ok = normalize(titles[0]) == normalize(EXPECTED_TITLE)
        year_ok = EXPECTED_YEAR in years
        if title_ok and year_ok:
            confirmed += 1
            check("live Crossref title+year", True, f"years={years}")
        elif title_ok and any(abs(y - EXPECTED_YEAR) <= 1 for y in years):
            confirmed += 1
            check("live Crossref title+year (print/online year note)", True, f"years={years}")
        else:
            failed += 1
            check("live Crossref title+year", False, f"title={titles[0]!r} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] live Crossref -- HTTP {e.code}")
        else:
            failed += 1
            check("live Crossref title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network etc.
        skipped += 1
        print(f"[SKIP] live Crossref -- {type(e).__name__}: {e}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        wid = data.get("id", "")
        title_ok = normalize(title) == normalize(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        if title_ok and year_ok:
            confirmed += 1
            check("live OpenAlex title+year", True, f"{wid} year={year}")
        elif title_ok and isinstance(year, int) and abs(year - EXPECTED_YEAR) <= 1:
            confirmed += 1
            check("live OpenAlex title+year (year note)", True, f"{wid} year={year}")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] live OpenAlex -- HTTP {e.code}")
        else:
            failed += 1
            check("live OpenAlex title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] live OpenAlex -- {type(e).__name__}: {e}")

    print(f"live summary: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("live: at least one provider confirms identity", confirmed >= 1 and failed == 0)


def load_record():
    """Return (record, source_note). Prefer the shard file next to the repo."""
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    if shard.exists():
        data = json.loads(shard.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
        for it in items:
            if it.get("id") == "PHYS-21105":
                return it, f"shard file {shard}"
    return RECORD_SNAPSHOT, "embedded snapshot (shard file not found)"


def offline_checks():
    rec, source = load_record()
    print(f"catalog record source: {source}")
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog: id is PHYS-21105", rec.get("id") == "PHYS-21105")
    check("catalog: title matches snapshot", rec.get("title") == EXPECTED_TITLE)
    check("catalog: publication_year 2020", rec.get("publication_year") == 2020)
    check("catalog: tier is tier2_simulation", ver.get("tier") == "tier2_simulation")
    check("catalog: adapter is docker_benchmark", ver.get("adapter") == "docker_benchmark")
    check(
        "catalog: verifier still pending",
        (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
        ver.get("verifier_repo", ""),
    )
    check(
        "catalog: statement is boilerplate",
        statement.startswith("Peer-reviewed open frontier"),
    )
    check(
        "catalog: entry flags community_audit_needed",
        rec.get("spec_audit") == "community_audit_needed",
    )
    pinning_keys_present = sorted(set(ver.keys()) & PINNING_KEYS)
    check(
        "catalog: verification object has zero pinning keys",
        pinning_keys_present == [],
        f"keys={sorted(ver.keys())}",
    )
    check(
        "catalog: criteria invoke an unnamed 'public baseline'",
        "public baseline" in criteria.lower(),
        criteria,
    )
    check(
        "catalog: criteria state no baseline value (no digits)",
        not any(ch.isdigit() for ch in criteria),
    )
    present_pinning = [t for t in PINNING_TERMS if t in text]
    check(
        "catalog: statement+criteria name no pinning term",
        present_pinning == [],
        f"present={present_pinning}",
    )
    present_subject = [t for t in SUBJECT_TERMS if t in text]
    check(
        "catalog: statement+criteria name no subject term",
        present_subject == [],
        f"present={present_subject}",
    )

    # --- SYNTHETIC exact-fraction fixtures (illustrative, not measurements) ---
    print("SYNTHETIC fixtures: exact fractions illustrating unstated-bar ambiguity")

    def verdict(score, bar):
        return score >= bar

    s = Fraction(3, 5)
    check("synthetic: score 3/5 passes bar 1/2", verdict(s, Fraction(1, 2)) is True)
    check("synthetic: score 3/5 fails bar 7/10 (opposite verdict)", verdict(s, Fraction(7, 10)) is False)
    check("synthetic control: 4/5 passes both bars", verdict(Fraction(4, 5), Fraction(1, 2)) and verdict(Fraction(4, 5), Fraction(7, 10)))
    check("synthetic control: 0 fails both bars", not verdict(Fraction(0), Fraction(1, 2)) and not verdict(Fraction(0), Fraction(7, 10)))

    def weighted(pair, weights):
        return (pair[0] * weights[0] + pair[1] * weights[1]) / (weights[0] + weights[1])

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    check(
        "synthetic: X beats Y under weighting (9,1)",
        weighted(x, (9, 1)) == Fraction(41, 50) and weighted(x, (9, 1)) > weighted(y, (9, 1)),
        f"X={weighted(x, (9, 1))} Y={weighted(y, (9, 1))}",
    )
    check(
        "synthetic: X loses to Y under weighting (1,9) (rank flip)",
        weighted(x, (1, 9)) == Fraction(9, 50) and weighted(x, (1, 9)) < weighted(y, (1, 9)),
        f"X={weighted(x, (1, 9))} Y={weighted(y, (1, 9))}",
    )


def main():
    offline = "--offline" in sys.argv[1:]
    if offline:
        offline_checks()
    else:
        live_check()
        offline_checks()
    passed = sum(1 for _, ok in RESULTS if ok)
    total = len(RESULTS)
    if passed == total:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
