#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21961 (Unsolved Science).

Problem: "Educational robotics: Open questions and new challenges"
(OpenAlex W1524002627, 2013, no DOI). The catalog grades this
open-questions survey as tier1_formal / exact_numeric_verifier with the
criterion "Formal proof (Lean 4 / Coq) or exact algebraic/numeric
verification with zero approximation", yet the entry names no theorem,
definition, robot platform, task, or metric, and the verifier is pending.

Modes:
  (default)  Live: verify source identity via the OpenAlex API, then run
             the offline catalog checks.
  --offline  No network: catalog checks + labeled SYNTHETIC fixture.

Stdlib only. Deterministic. Exit 0 iff OVERALL: PASS.
"""
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-21961"
OPENALEX_ID = "W1524002627"
EXPECTED_TITLE = "Educational robotics: Open questions and new challenges"
EXPECTED_YEAR = 2013

# Terms that would pin a formal-proof target if present in the entry text.
PINNING_TERMS = ["theorem", "lemma", "platform", "dataset", "metric",
                 "hypothesis", "task definition", "robot model"]
# Keys that would pin a target if present in the catalog entry.
PINNING_KEYS = ["theorem", "task", "metric", "dataset", "platform",
                "hypothesis", "definitions"]


def repo_root() -> Path:
    # artifacts/ -> FORM-21961/ -> solutions/ -> submissions/ -> repo root
    return Path(__file__).resolve().parents[4]


def load_catalog_entry() -> dict:
    shard = repo_root() / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"FAIL: {PROBLEM_ID} not found in {shard}")


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))
    return ok


def live_checks() -> bool:
    url = f"https://api.openalex.org/works/{OPENALEX_ID}"
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        work = json.loads(resp.read().decode("utf-8"))
    title = work.get("title") or ""
    year = work.get("publication_year")
    doi = work.get("doi")
    ok = True
    ok &= check("OpenAlex title matches catalog title",
                title == EXPECTED_TITLE, repr(title))
    ok &= check("OpenAlex title is an open-questions survey title",
                "Open questions" in title, repr(title))
    ok &= check("OpenAlex year == 2013", year == EXPECTED_YEAR, repr(year))
    # Honest DOI handling: this work has no DOI, so no Crossref check is run.
    ok &= check("OpenAlex DOI absent (no Crossref check applicable)",
                doi is None, repr(doi))
    return ok


def catalog_checks(entry: dict) -> bool:
    ver = entry.get("verification") or {}
    text = (entry.get("statement") or "") + " " + (ver.get("criteria") or "")
    low = text.lower()
    ok = True
    ok &= check("Catalog title contains 'Open questions'",
                "Open questions" in (entry.get("title") or ""))
    ok &= check("Status is open / community audit needed",
                entry.get("status") == "open"
                and entry.get("spec_audit") == "community_audit_needed")
    ok &= check("Statement is generic boilerplate",
                "Peer-reviewed open frontier" in (entry.get("statement") or ""))
    found = [t for t in PINNING_TERMS if t in low]
    ok &= check("Statement+criteria name no pinning term "
                "(theorem/platform/dataset/metric/...)",
                not found, f"found={found}")
    keys = set(entry) | set(ver)
    found_keys = [k for k in PINNING_KEYS if k in keys]
    ok &= check("Entry has no pinning keys (theorem/task/metric/...)",
                not found_keys, f"found={found_keys}")
    ok &= check("Tier is tier1_formal / exact_numeric_verifier",
                ver.get("tier") == "tier1_formal"
                and ver.get("adapter") == "exact_numeric_verifier")
    ok &= check("Verifier is pending",
                ver.get("verifier_repo") == "verifiers/pending/form-21961",
                repr(ver.get("verifier_repo")))
    ok &= check("Criteria demand a formal proof",
                "Formal proof" in (ver.get("criteria") or ""))
    ok &= check("Source is OpenAlex W1524002627 with no DOI URL",
                any(s.get("url") == f"https://openalex.org/{OPENALEX_ID}"
                    for s in entry.get("sources") or []))
    return ok


def synthetic_fixture() -> bool:
    """SYNTHETIC fixture (labeled synthetic; proves nothing about robotics).

    The criterion as written accepts any submission carrying a formal proof
    or exact verification. Three synthetic claims with different targets all
    pass identically, and a 1-of-N quantifier ambiguity flips the verdict.
    """
    print("SYNTHETIC fixture (not educational-robotics claims):")

    def passes_as_written(has_formal_proof: bool) -> bool:
        # The written criterion checks only for presence of a formal proof /
        # exact verification; it names no theorem, platform, task, or metric.
        return has_formal_proof

    claims = {
        "X proof of unrelated toy theorem": True,
        "Y proof about a different robot platform": True,
        "Z exact answer to one named open question": True,
        "control: no proof at all": False,
    }
    ok = True
    for name, has_proof in claims.items():
        got = passes_as_written(has_proof)
        ok &= check(f"synthetic claim '{name}' pass_as_written={got}",
                    got == has_proof)
    # Quantifier ambiguity with exact fractions: "open questions" is plural,
    # the criterion is singular. Solving 1 of 4 synthetic questions passes
    # under an "any" reading and fails under an "all" reading.
    solved, total = 1, 4
    frac = Fraction(solved, total)
    any_reading = frac > 0
    all_reading = frac == 1
    ok &= check("synthetic 1-of-4: 'any' reading passes, 'all' reading fails "
                "(opposite verdicts)", any_reading and not all_reading,
                f"solved fraction={frac}")
    return ok


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    entry = load_catalog_entry()
    ok = True
    if not offline:
        print("Live source check (OpenAlex):")
        ok &= live_checks()
    print("Catalog checks:")
    ok &= catalog_checks(entry)
    ok &= synthetic_fixture()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
