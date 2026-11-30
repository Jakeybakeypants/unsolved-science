#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21741 (Unsolved Science).

Problem: "A Survey on Hallucination in Large Language Models: Principles,
Taxonomy, Challenges, and Open Questions" (DOI 10.1145/3703155, 2025).

Claim audited: the catalog grades this survey as tier1_formal /
exact_numeric_verifier requiring a "Formal proof (Lean 4 / Coq) or exact
algebraic/numeric verification with zero approximation", yet the entry
names no theorem, definition, model, dataset, metric, or threshold to
prove or verify, and its verifier is pending. A survey with plural open
questions has no single provable statement, so the criterion as written
is target-blind and admits opposite verdicts for the same submission.

Modes:
  live (default): verify source identity via Crossref + OpenAlex.
  --offline: exact catalog checks + labeled SYNTHETIC fixtures (no network).

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL PASS.
Synthetic fixtures are labeled synthetic: they prove facts about the
catalog text / criterion logic only, never about LLMs or hallucination.
"""

import argparse
import json
import pathlib
import re
import sys
import urllib.request
from fractions import Fraction

DOI = "10.1145/3703155"
EXPECTED_YEAR = 2025
PROBLEM_ID = "FORM-21741"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))
    return bool(ok)


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "unsolved-science-audit/1.0 (FORM-21741 spec audit)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def run_live():
    print(f"Live source check for DOI {DOI} (FORM-21741)")
    crossref_title = None
    crossref_year = None
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        titles = msg.get("title") or [""]
        crossref_title = titles[0]
        parts = (msg.get("published") or {}).get("date-parts") or [[None]]
        crossref_year = parts[0][0]
        check("Crossref title contains 'Survey' and 'Hallucination'",
              "Survey" in crossref_title and "Hallucination" in crossref_title,
              repr(crossref_title[:90]))
        check("Crossref year == 2025", crossref_year == EXPECTED_YEAR,
              f"year={crossref_year}")
        check("Crossref type is journal-article (survey genre, not a theorem)",
              msg.get("type") == "journal-article", f"type={msg.get('type')}")
    except Exception as exc:  # network/API failure must fail loudly, not pass
        check("Crossref fetch", False, repr(exc))

    openalex_title = None
    openalex_year = None
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        openalex_title = data.get("title") or ""
        openalex_year = data.get("publication_year")
        check("OpenAlex title contains 'Survey' and 'Hallucination'",
              "Survey" in openalex_title and "Hallucination" in openalex_title,
              repr(openalex_title[:90]))
        check("OpenAlex year == 2025", openalex_year == EXPECTED_YEAR,
              f"year={openalex_year}")
        check("OpenAlex work id present", bool(data.get("id")),
              str(data.get("id")))
    except Exception as exc:
        check("OpenAlex fetch", False, repr(exc))

    if crossref_title and openalex_title:
        check("Crossref and OpenAlex titles agree",
              crossref_title.strip() == openalex_title.strip())


def find_catalog_entry():
    """Locate formal-sciences.json relative to this script or the cwd."""
    here = pathlib.Path(__file__).resolve()
    candidates = []
    for parent in [here.parent, *here.parents, pathlib.Path.cwd()]:
        candidates.append(parent / "web" / "data" / "shards" / "formal-sciences.json")
    for path in candidates:
        if path.is_file():
            items = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(items, dict):
                items = items.get("problems", items.get("items", []))
            for item in items:
                if item.get("id") == PROBLEM_ID:
                    return item
    return None


def run_offline():
    print(f"Offline exact test for {PROBLEM_ID} (no network)")
    entry = find_catalog_entry()
    if not check("Catalog entry FORM-21741 found", entry is not None):
        return
    title = entry.get("title", "")
    statement = entry.get("statement", "")
    verification = entry.get("verification", {}) or {}
    criteria = verification.get("criteria", "")
    text = f"{statement} {criteria}"

    check("Catalog title contains 'Survey'", "Survey" in title, repr(title[:80]))
    check("Catalog title contains 'Open Questions' (plural, not one theorem)",
          "Open Questions" in title)
    check("Tier is tier1_formal", verification.get("tier") == "tier1_formal",
          f"tier={verification.get('tier')}")
    check("Adapter is exact_numeric_verifier",
          verification.get("adapter") == "exact_numeric_verifier",
          f"adapter={verification.get('adapter')}")
    check("Criteria mention 'Formal proof'", "Formal proof" in criteria)
    check("Verifier is pending",
          verification.get("verifier_repo") == "verifiers/pending/form-21741",
          f"verifier_repo={verification.get('verifier_repo')}")

    # The entry must name a target to be provable/verifiable. Assert the
    # target vocabulary is absent from statement+criteria (word-boundary).
    for term in ["theorem", "definition", "dataset", "metric", "threshold",
                 "baseline"]:
        present = re.search(rf"\b{term}\b", text, flags=re.IGNORECASE) is not None
        check(f"Statement+criteria name no '{term}'", not present)

    # --- SYNTHETIC fixture 1 (labeled synthetic; exact fractions) ---
    # Same synthetic submission, opposite verdicts: a synthetic model
    # hallucinates 30/200 = 3/20 of answers. The catalog states no
    # metric or threshold, so "zero approximation" verification has no
    # pinned pass bar. Threshold 1/10 rejects it; threshold 1/5 accepts.
    rate = Fraction(30, 200)
    strict = Fraction(1, 10)
    lenient = Fraction(1, 5)
    verdict_strict = rate <= strict
    verdict_lenient = rate <= lenient
    print(f"SYNTHETIC fixture 1: rate={rate} strict<={strict} -> {verdict_strict}; "
          f"lenient<={lenient} -> {verdict_lenient} (synthetic, not an LLM result)")
    check("SYNTHETIC: same rate fails strict threshold", verdict_strict is False)
    check("SYNTHETIC: same rate passes lenient threshold", verdict_lenient is True)
    check("SYNTHETIC: verdicts disagree (criterion underdetermined)",
          verdict_strict != verdict_lenient)

    # --- SYNTHETIC fixture 2 (labeled synthetic; target-blindness) ---
    # As written, the criterion only asks for a formal-looking proof /
    # exact verification artifact. It names no theorem, so a synthetic
    # taxonomy restatement, a synthetic answer to one open question, and
    # a synthetic answer to a different open question all satisfy the
    # text identically; only the no-artifact control fails.
    def pass_as_written(has_formal_artifact):
        return bool(has_formal_artifact)

    claims = {
        "SYNTHETIC taxonomy restatement with formal notation": True,
        "SYNTHETIC answer to open question #1 with formal notation": True,
        "SYNTHETIC answer to a different open question with formal notation": True,
        "SYNTHETIC control: no artifact": False,
    }
    for label, has_artifact in claims.items():
        print(f"{label}: pass_as_written={pass_as_written(has_artifact)}")
    check("SYNTHETIC: three distinct targets all pass as written",
          all(pass_as_written(True) for _ in range(3)))
    check("SYNTHETIC: no-artifact control fails", pass_as_written(False) is False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="run the offline exact test (no network)")
    args = parser.parse_args()
    if args.offline:
        run_offline()
    else:
        run_live()
    overall = bool(RESULTS) and all(RESULTS)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
