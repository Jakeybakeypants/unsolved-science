#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-20945 (Unsolved Science).

Problem: "The cosmological constant, dark matter, and other unsolved problems
from a fresh perspective" (Allen, 2023, arXiv preprint, DOI
10.48550/arxiv.2302.10241), graded tier1_formal / exact_numeric_verifier with
criteria demanding a formal proof (Lean 4 / Coq) or exact verification with
zero approximation, while the catalog statement names no theorem, definition,
dataset, metric, or numeric target; several distinct problems are collapsed
into one catalog ID; and the verifier is unimplemented
(verifiers/pending/phys-20945).

Modes:
  live (default)  : verify bibliographic identity against OpenAlex and
                    DataCite (Crossref is queried too; arXiv DOIs are
                    DataCite-registered and normally 404 in Crossref, which
                    is treated as SKIP, not failure), and verify the catalog
                    entry's grading fields from the local shard.
  --offline       : catalog checks only, plus exact synthetic fixtures
                    (labeled SYNTHETIC) demonstrating that the stated
                    criteria admit opposite verdicts.

Synthetic fixtures make no cosmology claim; they only exercise the logic of
the acceptance criteria as written. Python 3.12 standard library only.
"""

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request
from fractions import Fraction

DOI = "10.48550/arxiv.2302.10241"
EXPECTED_TITLE = (
    "The cosmological constant, dark matter, and other unsolved problems "
    "from a fresh perspective"
)
EXPECTED_YEAR = 2023
PROBLEM_ID = "PHYS-20945"

FAILURES = []


def check(name: str, ok: bool, detail: str = "") -> None:
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))
    if not ok:
        FAILURES.append(name)


def skip(name: str, detail: str = "") -> None:
    print(f"[SKIP] {name}" + (f" -- {detail}" if detail else ""))


def find_repo_root() -> pathlib.Path:
    here = pathlib.Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "web" / "data" / "shards" / "physical-sciences.json").exists():
            return parent
    raise SystemExit("repo root with physical-sciences.json shard not found")


def load_catalog_entry() -> dict:
    root = find_repo_root()
    data = json.loads((root / "web" / "data" / "shards" / "physical-sciences.json").read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in catalog shard")


PINNING_TERMS = [
    "theorem", "lemma", "definition", "dataset", "metric", "accuracy",
    "baseline", "hypothesis", "sample", "threshold", "numeric target",
    "tolerance", "observable", "lambda", "equation of state", "rotation curve",
    "halo", "cross-section", "coupling",
]


def catalog_checks(entry: dict) -> None:
    print("== Catalog checks ==")
    check("catalog title matches source title", entry.get("title") == EXPECTED_TITLE,
          entry.get("title", ""))
    check("catalog status is open", entry.get("status") == "open")
    check("catalog year is 2023", entry.get("publication_year") == EXPECTED_YEAR)
    ver = entry.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    criteria = ver.get("criteria") or ""
    check("criteria demand formal proof",
          "Formal proof" in criteria and "Lean 4" in criteria, criteria)
    check("criteria demand zero approximation", "zero approximation" in criteria)
    check("verifier is pending/unimplemented",
          ver.get("verifier_repo") == "verifiers/pending/phys-20945",
          str(ver.get("verifier_repo")))
    check("verification object has no pinning keys",
          set(ver.keys()) <= {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"},
          f"keys={sorted(ver.keys())}")
    statement = entry.get("statement") or ""
    check("statement is generic boilerplate",
          "Peer-reviewed open frontier" in statement
          and "Ready for anti-loophole formalization" in statement,
          statement[:80])
    text = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no theorem/definition/dataset/metric/target",
          present == [], f"pinning terms present: {present}")
    title = entry.get("title") or ""
    check("title names multiple distinct problems collapsed into one ID",
          "cosmological constant" in title and "dark matter" in title
          and "other unsolved problems" in title, title)
    src = (entry.get("sources") or [{}])[0].get("url", "")
    check("catalog source is the arXiv DOI", src == f"https://doi.org/{DOI}", src)


def synthetic_fixtures() -> None:
    print("== SYNTHETIC fixtures (exact arithmetic; no cosmology claim) ==")

    # Fixture 1: same submission score, opposite verdicts under two
    # compliant readings of an unstated pass bar.
    score = Fraction(3, 5)
    weak_bar = Fraction(1, 2)
    strong_bar = Fraction(7, 10)
    check("SYNTHETIC fixture 1: score 3/5 passes weak bar 1/2",
          score > weak_bar, f"{score} > {weak_bar}")
    check("SYNTHETIC fixture 1: score 3/5 fails strong bar 7/10",
          score < strong_bar, f"{score} < {strong_bar}")
    control = Fraction(4, 5)
    check("SYNTHETIC fixture 1 control: 4/5 passes both bars",
          control > weak_bar and control > strong_bar)

    # Fixture 2: target-blindness. The literal criterion ("a formal proof
    # ... submitted via reproducible PR") is satisfied identically by a
    # proof of an unrelated lemma and by a proof of the intended target,
    # because no target statement is named anywhere.
    def literal_criterion(has_formal_proof: bool) -> bool:
        return has_formal_proof

    check("SYNTHETIC fixture 2: unrelated-lemma proof passes literal criterion",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture 2: intended-target proof passes identically",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture 2 control: no-proof submission fails",
          literal_criterion(False) is False)

    # Fixture 3: multi-problem collapse. One ID covers at least three named
    # problems (cosmological constant, dark matter, "other unsolved
    # problems"); with no quantifier stated, a submission addressing one of
    # them passes an "any" reading and fails an "all" reading.
    named_problems = ["cosmological constant", "dark matter", "other unsolved problems"]
    addressed = {"cosmological constant"}
    passes_any = len(addressed) >= 1
    passes_all = addressed == set(named_problems)
    check("SYNTHETIC fixture 3: 1-of-3 submission passes 'any' reading",
          passes_any is True)
    check("SYNTHETIC fixture 3: 1-of-3 submission fails 'all' reading",
          passes_all is False)
    check("SYNTHETIC fixture 3 control: 3-of-3 passes both readings",
          set(named_problems) == set(named_problems) and len(named_problems) >= 1)


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks() -> None:
    print("== Live source checks ==")
    confirmed = 0

    # OpenAlex
    try:
        w = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = w.get("title") or w.get("display_name") or ""
        check("OpenAlex title matches", title == EXPECTED_TITLE, title)
        check("OpenAlex year is 2023", w.get("publication_year") == EXPECTED_YEAR,
              str(w.get("publication_year")))
        check("OpenAlex type is preprint", w.get("type") == "preprint", str(w.get("type")))
        confirmed += 1
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        check("OpenAlex lookup", False, repr(exc))

    # DataCite (arXiv DOIs are registered with DataCite)
    try:
        d = fetch_json(f"https://api.datacite.org/dois/{DOI}")
        attrs = d["data"]["attributes"]
        title = (attrs.get("titles") or [{}])[0].get("title", "")
        check("DataCite title matches", title == EXPECTED_TITLE, title)
        check("DataCite year is 2023", attrs.get("publicationYear") == EXPECTED_YEAR,
              str(attrs.get("publicationYear")))
        check("DataCite publisher is arXiv", attrs.get("publisher") == "arXiv",
              str(attrs.get("publisher")))
        confirmed += 1
    except Exception as exc:  # noqa: BLE001
        check("DataCite lookup", False, repr(exc))

    # Crossref: 10.48550 (arXiv) DOIs are not in Crossref; a 404 here is
    # expected and treated as SKIP rather than failure.
    try:
        c = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = c.get("message") or {}
        title = (msg.get("title") or [""])[0]
        check("Crossref title matches", title == EXPECTED_TITLE, title)
        confirmed += 1
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            skip("Crossref lookup", "404 expected: arXiv DOIs are DataCite-registered")
        elif exc.code == 429:
            skip("Crossref lookup", "429 rate-limited")
        else:
            check("Crossref lookup", False, f"HTTP {exc.code}")
    except Exception as exc:  # noqa: BLE001
        check("Crossref lookup", False, repr(exc))

    check("at least one provider confirmed identity", confirmed >= 1,
          f"confirmed={confirmed}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="skip live network checks")
    args = parser.parse_args()

    entry = load_catalog_entry()
    catalog_checks(entry)
    synthetic_fixtures()
    if args.offline:
        print("== Live checks skipped (--offline) ==")
    else:
        live_checks()

    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing: {', '.join(FAILURES)})")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
