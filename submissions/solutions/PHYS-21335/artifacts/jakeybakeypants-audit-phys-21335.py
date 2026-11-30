#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21335 (Unsolved Science).

Checks (1) live bibliographic identity of DOI 10.17351/ests2023.2917 via
Crossref + OpenAlex, and (2) offline catalog facts: the entry is graded
tier1_formal / exact_numeric_verifier with a pending verifier and a
boilerplate statement that names no theorem/definition/dataset/metric/
numeric target. Labeled SYNTHETIC exact fixtures then show the acceptance
criterion admits opposite verdicts (target-blind + unstated-bar flips).
Bibliographic + catalog-text checks only; no carbon-capture claim is made.

Usage:
  python3.12 jakeybakeypants-audit-phys-21335.py           # live + offline
  python3.12 jakeybakeypants-audit-phys-21335.py --offline # offline only
Exit code 0 iff OVERALL: PASS.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.17351/ests2023.2917"
EXPECTED_TITLE = (
    "What Do We Mean When We Say Carbon Capture and Storage? "
    "STS and the Open Questions of a Technology in Emergence"
)
EXPECTED_YEAR = 2025
CATALOG_REL = "web/data/shards/physical-sciences.json"
UA = {"User-Agent": "muse-unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"}

failures = []


def check(name, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def fetch_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or []
        title = titles[0] if titles else ""
        year = None
        for key in ("published", "published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        ok = title.strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR
        check("crossref title+year", ok, f"title={title!r} year={year}")
        confirmed += ok
    except Exception as exc:  # 429 etc -> SKIP, need >=1 provider
        print(f"[SKIP] crossref -- {exc}")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = title.strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR
        check("openalex title+year", ok, f"title={title!r} year={year} id={data.get('id')}")
        confirmed += ok
    except Exception as exc:
        print(f"[SKIP] openalex -- {exc}")
    check("live identity confirmed by >=1 provider", confirmed >= 1, f"confirmed={confirmed}")


def find_catalog():
    here = Path(__file__).resolve()
    for parent in here.parents:
        cand = parent / CATALOG_REL
        if cand.exists():
            return cand
    return None


def offline_checks():
    path = find_catalog()
    check("catalog shard located", path is not None, str(path))
    if path is None:
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == "PHYS-21335"), None)
    check("catalog entry PHYS-21335 exists", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("title matches source paper", entry.get("title") == EXPECTED_TITLE)
    check("status open", entry.get("status") == "open")
    check("tier tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-21335")
    check("criteria demand formal proof", "formal proof" in criteria.lower())
    check("criteria demand zero approximation", "zero approximation" in criteria.lower())
    check("boilerplate statement", "peer-reviewed open frontier" in statement.lower())

    pinning_terms = [
        "theorem", "lemma", "definition", "dataset", "metric", "accuracy",
        "baseline", "hypothesis", "sample", "threshold", "numeric target",
        "capture rate", "tonnes", "tco2", "leakage", "storage site",
        "emissions", "sequestration rate",
    ]
    present = [t for t in pinning_terms if t in text]
    check("no pinning terms in statement+criteria", not present, f"present={present}")
    pinning_keys = [k for k in ver if k not in
                    ("tier", "adapter", "verifier_repo", "criteria", "compute_runs_on")]
    check("no pinning keys in verification object", not pinning_keys, f"keys={pinning_keys}")

    # ---- SYNTHETIC exact fixtures (labeled synthetic; arithmetic only) ----
    # Fixture 1: unstated-bar flip. Same synthetic score, opposite verdicts.
    score = Fraction(3, 5)
    weak_bar, strong_bar = Fraction(1, 2), Fraction(7, 10)
    control = Fraction(4, 5)
    check("SYNTHETIC fixture1: 3/5 passes bar 1/2", score > weak_bar)
    check("SYNTHETIC fixture1: 3/5 fails bar 7/10", not score > strong_bar)
    check("SYNTHETIC fixture1: control 4/5 passes both bars",
          control > weak_bar and control > strong_bar)

    # Fixture 2: target-blindness. Literal criterion "a formal proof exists"
    # cannot distinguish intended-target proof from unrelated-lemma proof.
    def literal_criterion(has_formal_proof):
        return bool(has_formal_proof)

    intended = literal_criterion(True)   # proof of the intended claim
    unrelated = literal_criterion(True)  # proof of an unrelated lemma
    none = literal_criterion(False)      # no proof
    check("SYNTHETIC fixture2: unrelated proof passes like intended proof",
          intended == unrelated == True)
    check("SYNTHETIC fixture2: no-proof control fails", none is False)

    # Fixture 3: metric-weighting rank flip (exact integers).
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
    check("SYNTHETIC fixture3: W1 ranks X>Y (82>50)", dot(x, w1) == 82 and dot(y, w1) == 50 and dot(x, w1) > dot(y, w1))
    check("SYNTHETIC fixture3: W2 ranks X<Y (18<50)", dot(x, w2) == 18 and dot(y, w2) == 50 and dot(x, w2) < dot(y, w2))


def main():
    offline_only = "--offline" in sys.argv
    if not offline_only:
        live_checks()
    offline_checks()
    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failed: {failures})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
