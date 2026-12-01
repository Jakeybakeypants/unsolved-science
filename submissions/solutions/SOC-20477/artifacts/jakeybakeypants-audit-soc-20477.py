#!/usr/bin/env python3
"""Spec audit for SOC-20477: "Unsolved Problems in Comparing Brain Sizes in Homo Sapiens".

Catalog entry: web/data/shards/social-sciences.json, SOC-20477.
Source paper (credited, bibliographic identity only):
  Peters, Jancke, Staiger, Schlaug, Huang & Steinmetz (1998),
  "Unsolved Problems in Comparing Brain Sizes in Homo Sapiens",
  Brain and Cognition. DOI https://doi.org/10.1006/brcg.1998.0983

This artifact demonstrates a concrete acceptance-criterion failure: the title
names plural "Unsolved Problems" about comparing brain sizes, yet the catalog
gives ONE tier3_hybrid_lab / protocol_peer_review target whose statement and
criteria name no brain-size measure, population/sample, covariate adjustment,
dataset, statistical test, falsification criterion, or enumeration of the
problems. As written, any brain-size comparison could be presented as
confirmation and no result could refute it; the plural problems are
indistinguishable.

Live mode verifies bibliographic identity only (Crossref + OpenAlex
title/year agreement). It does NOT reconstruct the paper's problem list and
makes NO claim about real brain sizes or any group difference.
--offline mode checks the catalog entry and runs a clearly labeled SYNTHETIC
boolean fixture: distinct synthetic comparisons all pass as written while a
no-evidence control fails. The synthetic fixtures prove criterion failure
only; they assert nothing about real brain sizes.

Python 3.12 standard library only. Deterministic.
Usage:
  python3.12 jakeybakeypants-audit-soc-20477.py            # live source check
  python3.12 jakeybakeypants-audit-soc-20477.py --offline  # offline exact test
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.request

PROBLEM_ID = "SOC-20477"
DOI = "10.1006/brcg.1998.0983"
EXPECTED_TITLE = "Unsolved Problems in Comparing Brain Sizes in Homo Sapiens"
EXPECTED_YEAR = 1998
EXPECTED_TIER = "tier3_hybrid_lab"
EXPECTED_ADAPTER = "protocol_peer_review"
EXPECTED_VERIFIER = "verifiers/pending/soc-20477"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

CROSSREF_URL = "https://api.crossref.org/works/10.1006/brcg.1998.0983"
OPENALEX_URL = "https://api.openalex.org/works/https://doi.org/10.1006/brcg.1998.0983"

# Transparent keyword screens: if any of these appeared in statement+criteria,
# the entry would name that element. None do (checked in --offline mode).
MEASURE_TERMS = [
    "volume", "weight", "mass", "mri", "voxel", "intracranial", "cranial",
    "circumference", "cortical thickness", "surface area", "head size",
    "brain weight", "brain volume", "cm3", "cm^3", "grams", "ml",
]
POPULATION_TERMS = [
    "adults", "children", "adolescents", "elderly", "sample", "cohort",
    "participants", "subjects", "population", "n =", "n=", "recruited",
]
COVARIATE_TERMS = [
    "height", "body mass", "body size", "allometric", "covariate",
    "adjusted for", "controlling for", "age-adjusted", "sex-adjusted",
]
DATASET_TERMS = [
    "dataset", "database", "autopsy", "postmortem", "imaging", "scan",
    "registry", "archive",
]
TEST_TERMS = [
    "t-test", "anova", "regression", "p <", "p<", "significance",
    "effect size", "cohen", "confidence interval", "statistical test",
]
FALSIFICATION_TERMS = [
    "falsif", "refut", "reject", "null hypothesis", "would count against",
    "disconfirm",
]
ENUMERATION_TERMS = [
    "problem 1", "problem 2", "(1)", "(2)", "first problem",
    "second problem", "subproblem", "sub-problem",
]


def report(name: str, ok: bool, detail: str = "") -> bool:
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))
    return ok


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "muse-unsolved-science/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def crossref_year(message: dict) -> int | None:
    for key in ("published", "published-print", "published-online", "issued"):
        parts = (message.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            return int(parts[0][0])
    return None


def live_checks() -> bool:
    ok = True
    print("== Live bibliographic identity check (title/year only) ==")
    try:
        crossref = fetch_json(CROSSREF_URL).get("message", {})
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: crossref fetch -- {exc!r}")
        print("OVERALL FAIL")
        return False
    cr_title = (crossref.get("title") or [""])[0]
    cr_year = crossref_year(crossref)
    ok &= report("crossref title matches catalog title", cr_title == EXPECTED_TITLE, repr(cr_title))
    ok &= report("crossref year == 1998", cr_year == EXPECTED_YEAR, repr(cr_year))
    ok &= report("crossref DOI matches", crossref.get("DOI") == DOI, repr(crossref.get("DOI")))

    try:
        openalex = fetch_json(OPENALEX_URL)
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: openalex fetch -- {exc!r}")
        print("OVERALL FAIL")
        return False
    oa_title = openalex.get("title") or openalex.get("display_name") or ""
    oa_year = openalex.get("publication_year")
    ok &= report("openalex title matches catalog title", oa_title == EXPECTED_TITLE, repr(oa_title))
    ok &= report("openalex year == 1998", oa_year == EXPECTED_YEAR, repr(oa_year))
    ok &= report(
        "crossref/openalex title agreement",
        cr_title == oa_title,
        f"crossref={cr_title!r} openalex={oa_title!r}",
    )
    ok &= report(
        "crossref/openalex year agreement",
        cr_year == oa_year,
        f"crossref={cr_year!r} openalex={oa_year!r}",
    )
    print(f"live titles: crossref={cr_title!r} openalex={oa_title!r}")
    print(f"live years: crossref={cr_year!r} openalex={oa_year!r}")
    print("OVERALL PASS" if ok else "OVERALL FAIL")
    return ok


def load_entry() -> dict:
    root = pathlib.Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "social-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    problems = data if isinstance(data, list) else data.get("problems", [])
    for entry in problems:
        if entry.get("id") == PROBLEM_ID:
            return entry
    raise SystemExit(f"FAIL: {PROBLEM_ID} not found in {shard}")


def names_none(text: str, terms: list[str]) -> bool:
    lowered = text.lower()
    return all(term not in lowered for term in terms)


def offline_checks() -> bool:
    ok = True
    print("== Offline exact test (catalog entry + synthetic fixture) ==")
    entry = load_entry()
    verification = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = verification.get("criteria") or ""
    combined = f"{statement}\n{criteria}"

    ok &= report("entry id is SOC-20477", entry.get("id") == PROBLEM_ID, repr(entry.get("id")))
    ok &= report("entry title matches", entry.get("title") == EXPECTED_TITLE, repr(entry.get("title")))
    ok &= report("tier is tier3_hybrid_lab", verification.get("tier") == EXPECTED_TIER, repr(verification.get("tier")))
    ok &= report("adapter is protocol_peer_review", verification.get("adapter") == EXPECTED_ADAPTER, repr(verification.get("adapter")))
    ok &= report("verifier is verifiers/pending/soc-20477", verification.get("verifier_repo") == EXPECTED_VERIFIER, repr(verification.get("verifier_repo")))
    ok &= report("criteria is generic two-stage text", criteria == EXPECTED_CRITERIA, repr(criteria))
    ok &= report("spec_audit is community_audit_needed", entry.get("spec_audit") == "community_audit_needed", repr(entry.get("spec_audit")))

    title = entry.get("title") or ""
    ok &= report("title is plural ('Problems')", "Problems" in title, repr(title))
    ok &= report(
        "no enumerated subproblems in entry keys",
        not any(k in entry for k in ("subproblems", "sub_problems", "problems_list", "milestones")),
        f"keys={sorted(entry.keys())}",
    )

    ok &= report("statement+criteria name no brain-size measure", names_none(combined, MEASURE_TERMS))
    ok &= report("statement+criteria name no population/sample", names_none(combined, POPULATION_TERMS))
    ok &= report("statement+criteria name no covariate adjustment", names_none(combined, COVARIATE_TERMS))
    ok &= report("statement+criteria name no dataset", names_none(combined, DATASET_TERMS))
    ok &= report("statement+criteria name no statistical test", names_none(combined, TEST_TERMS))
    ok &= report("statement+criteria name no falsification criterion", names_none(combined, FALSIFICATION_TERMS))
    ok &= report("statement+criteria name no enumeration of problems", names_none(combined, ENUMERATION_TERMS))

    # SYNTHETIC boolean fixture (labeled; proves criterion failure only).
    # The written criterion requires no named measure/population/covariate/
    # dataset/test/falsification, so the only implementable predicate is
    # "some evidence was presented". Distinct synthetic comparisons all pass;
    # a no-evidence control fails. Nothing here asserts anything about real
    # brain sizes or any group difference.
    print("-- SYNTHETIC fixture (criterion-failure demonstration only) --")

    def passes_as_written(record: dict) -> bool:
        return bool(record.get("evidence_present"))

    synthetic = [
        {"label": "SYNTHETIC-A volume comparison, unadjusted", "evidence_present": True},
        {"label": "SYNTHETIC-B weight comparison, different sample", "evidence_present": True},
        {"label": "SYNTHETIC-C circumference comparison, different test", "evidence_present": True},
        {"label": "SYNTHETIC-D opposite-direction comparison", "evidence_present": True},
    ]
    control = {"label": "SYNTHETIC control: no evidence presented", "evidence_present": False}

    all_synthetic_pass = all(passes_as_written(r) for r in synthetic)
    ok &= report(
        "synthetic: distinct comparisons all pass as written (indistinguishable)",
        all_synthetic_pass,
        "; ".join(r["label"] for r in synthetic),
    )
    ok &= report(
        "synthetic: no-evidence control fails",
        not passes_as_written(control),
        control["label"],
    )
    ok &= report(
        "synthetic: criterion cannot distinguish the plural problems",
        all_synthetic_pass and not passes_as_written(control),
    )

    print("OVERALL PASS" if ok else "OVERALL FAIL")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="run offline exact test only")
    args = parser.parse_args()
    ok = offline_checks() if args.offline else live_checks()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
