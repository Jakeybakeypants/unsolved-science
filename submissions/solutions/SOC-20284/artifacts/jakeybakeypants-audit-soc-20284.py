#!/usr/bin/env python3
"""Spec audit artifact for SOC-20284: "A Grand Challenges-Based Research
Agenda for Scholarly Communication and Information Science" (Altman &
Bourg, 2018; DOI 10.21428/62b3421f).

This is a specification audit only. It claims NO scholarly-communication
or information-science result and does NOT enumerate the paper's agenda
items. It demonstrates one concrete failure: the catalog grades a
research-agenda paper -- by its own title, a plural set of grand
challenges for a whole field -- as a SINGLE tier3_hybrid_lab two-stage
lab-validation problem (protocol_peer_review, verifier
verifiers/pending/soc-20284) whose acceptance criteria name zero
hypotheses, datasets, metrics, thresholds, lab protocols, or review
panels/rubrics. As written, vacuous stage-1 screens satisfy the criteria
while progress on the actual agenda is unmeasurable.

Limitation: Crossref and OpenAlex provide no abstract for this DOI, so
this audit rests on bibliographic identity (title/year/authors) plus the
catalog specification only. No challenge list is asserted.

Modes:
  live (default): queries Crossref and OpenAlex for the DOI and checks
    bibliographic identity only (title/year agreement), then runs the
    exact vacuous-screen demonstration.
  --offline: reads web/data/shards/social-sciences.json, asserts
    tier/adapter/criteria/verifier, asserts statement+criteria name zero
    validation targets (transparent string/key checks), checks the
    title's agenda/plural signal, and runs the exact vacuous-screen
    demonstration with a clearly labeled SYNTHETIC fixture.

Run:
  python3.12 submissions/solutions/SOC-20284/artifacts/jakeybakeypants-audit-soc-20284.py
  python3.12 submissions/solutions/SOC-20284/artifacts/jakeybakeypants-audit-soc-20284.py --offline

Prints PASS/FAIL per check and OVERALL PASS/FAIL; exits non-zero on fail.
Python 3.12 standard library only. Deterministic; no randomness.

Prior work credited: Micah Altman and Chris Bourg, "A Grand
Challenges-Based Research Agenda for Scholarly Communication and
Information Science" (2018), https://doi.org/10.21428/62b3421f. This
audit credits that work and addresses only how the Unsolved Science
catalog specifies SOC-20284.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.request

USER_AGENT = "unsolved-science-soc20284-spec-audit/1.0"
DOI = "10.21428/62b3421f"
EXPECTED_TITLE = ("A Grand Challenges-Based Research Agenda for Scholarly "
                  "Communication and Information Science")
EXPECTED_YEAR = 2018
PROBLEM_ID = "SOC-20284"

CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
OPENALEX_URL = f"https://api.openalex.org/works/doi:{DOI}"

# Validation-target vocabulary that a well-formed two-stage lab-validation
# specification would name. The audit checks that NONE of these appear in
# the catalog statement or acceptance criteria (transparent string check).
# Generic words the boilerplate does contain ("benchmarking",
# "screening", "review", "validation") are deliberately NOT in this list:
# they appear without specifying any target.
TARGET_TERMS = (
    "hypothesis",
    "dataset",
    "metric",
    "threshold",
    "baseline",
    "protocol",
    "rubric",
    "panel",
    "sample size",
    "accuracy",
    "f1",
    "auc",
    "leaderboard",
    "test set",
    "held-out",
    "held out",
)

# Keys that would indicate a validation specification if present on the
# catalog entry or its verification block. ("metric" is a legitimate
# optional verification key in the problem schema; its absence here is
# part of the finding.)
TARGET_KEYS = (
    "hypothesis",
    "dataset",
    "metric",
    "threshold",
    "baseline",
    "protocol",
    "rubric",
    "panel",
)

RESULTS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> bool:
    RESULTS.append((name, ok, detail))
    status = "PASS" if ok else "FAIL"
    suffix = f" -- {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")
    return ok


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def normalize_title(title: str) -> str:
    return " ".join(title.lower().split()).strip(" .")


def run_live() -> None:
    print("=== LIVE bibliographic identity check (Crossref + OpenAlex) ===")
    print(f"DOI: {DOI}")
    print("Scope: title/year agreement only. Crossref/OpenAlex provide no")
    print("abstract for this DOI, so no agenda items are verified or")
    print("asserted; the audit rests on bibliographic identity plus the")
    print("catalog specification.")

    cr_title = cr_year = None
    try:
        cr_msg = http_get_json(CROSSREF_URL)["message"]
        cr_title = (cr_msg.get("title") or [""])[0]
        cr_year = (cr_msg.get("issued", {}).get("date-parts")
                   or [[None]])[0][0]
        cr_type = cr_msg.get("type")
        cr_container = (cr_msg.get("container-title") or [""])[0]
        cr_authors = [
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in cr_msg.get("author", [])
        ]
        cr_citations = cr_msg.get("is-referenced-by-count")
        cr_has_abstract = bool(cr_msg.get("abstract"))
        print(f"[SOURCE] Crossref title: {cr_title}")
        print(f"[SOURCE] Crossref year: {cr_year}  type: {cr_type}  "
              f"container: {cr_container}")
        print(f"[SOURCE] Crossref authors: {', '.join(cr_authors)}")
        print(f"[SOURCE] Crossref is-referenced-by-count: {cr_citations}")
        print(f"[SOURCE] Crossref abstract present: {cr_has_abstract}")
        check("Crossref title matches catalog title",
              normalize_title(cr_title) == normalize_title(EXPECTED_TITLE),
              cr_title)
        check("Crossref year == 2018", cr_year == EXPECTED_YEAR,
              f"got {cr_year}")
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        check("Crossref fetch succeeds", False, repr(exc))

    oa_title = oa_year = None
    try:
        oa = http_get_json(OPENALEX_URL)
        oa_title = oa.get("title") or oa.get("display_name") or ""
        oa_year = oa.get("publication_year")
        oa_authors = [
            (a.get("author") or {}).get("display_name", "")
            for a in oa.get("authorships", [])
        ]
        oa_has_abstract = bool(oa.get("abstract_inverted_index"))
        print(f"[SOURCE] OpenAlex id: {oa.get('id')}")
        print(f"[SOURCE] OpenAlex title: {oa_title}")
        print(f"[SOURCE] OpenAlex year: {oa_year}  type: {oa.get('type')}  "
              f"cited_by_count: {oa.get('cited_by_count')}")
        print(f"[SOURCE] OpenAlex authors: {', '.join(oa_authors)}")
        print(f"[SOURCE] OpenAlex abstract present: {oa_has_abstract}")
        check("OpenAlex title matches catalog title",
              normalize_title(oa_title) == normalize_title(EXPECTED_TITLE),
              oa_title)
        check("OpenAlex year == 2018", oa_year == EXPECTED_YEAR,
              f"got {oa_year}")
        check("Crossref and OpenAlex agree on title and year",
              cr_title is not None and oa_title is not None
              and normalize_title(cr_title) == normalize_title(oa_title)
              and cr_year == oa_year == EXPECTED_YEAR,
              f"crossref=({cr_title!r}, {cr_year}) "
              f"openalex=({oa_title!r}, {oa_year})")
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        check("OpenAlex fetch succeeds", False, repr(exc))


def find_shard() -> pathlib.Path | None:
    here = pathlib.Path(__file__).resolve()
    # .../submissions/solutions/SOC-20284/artifacts/<this file>
    repo_root = here.parents[4]
    candidates = [
        repo_root / "web" / "data" / "shards" / "social-sciences.json",
        pathlib.Path.cwd() / "web" / "data" / "shards" / "social-sciences.json",
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    return None


def run_offline_catalog_checks() -> None:
    print("=== OFFLINE catalog-spec check (social-sciences.json) ===")
    shard = find_shard()
    if not check("Shard file web/data/shards/social-sciences.json found",
                 shard is not None):
        return
    entries = json.loads(shard.read_text(encoding="utf-8"))
    entry = next((e for e in entries if e.get("id") == PROBLEM_ID), None)
    if not check(f"Catalog entry {PROBLEM_ID} found in shard",
                 entry is not None):
        return

    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    print(f"[SOURCE] title: {entry.get('title')}")
    print(f"[SOURCE] tier: {ver.get('tier')}  adapter: {ver.get('adapter')}")
    print(f"[SOURCE] verifier_repo: {ver.get('verifier_repo')}")
    print(f"[SOURCE] criteria: {criteria}")
    print(f"[SOURCE] statement: {statement}")

    check("tier == tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab",
          str(ver.get("tier")))
    check("adapter == protocol_peer_review",
          ver.get("adapter") == "protocol_peer_review",
          str(ver.get("adapter")))
    check("criteria describe generic two-stage validation",
          "Two-stage validation" in criteria
          and "screening" in criteria
          and ("lab confirmation" in criteria or "expert review" in criteria),
          criteria)
    check("verifier_repo is pending (no verifier exists to run)",
          str(ver.get("verifier_repo", "")).startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))

    haystack = (statement + " " + criteria).lower()
    terms_found = [t for t in TARGET_TERMS if t in haystack]
    check("statement+criteria name zero validation targets "
          "(hypothesis/dataset/metric/threshold/protocol/rubric/...)",
          terms_found == [], f"found={terms_found}")
    keys_found = [k for k in TARGET_KEYS if k in entry or k in ver]
    check("entry/verification carry zero validation-target keys",
          keys_found == [], f"found={keys_found}")
    digits = [tok for tok in criteria.replace("(", " ").replace(")", " ").split()
              if tok.isdigit()]
    check("criteria contain zero numeric thresholds", digits == [],
          f"found={digits}")

    title = entry.get("title") or ""
    check("title signals a plural research agenda, not one validation target",
          "Grand Challenges" in title and "Research Agenda" in title,
          title)


def vacuous_screen_demonstration() -> None:
    """Exact demonstration (integer arithmetic, zero approximation) that
    the criteria as written admit vacuous stage-1 screens. Stage 1
    'reproducible in-silico / analytical screening' with no named metric
    or threshold is satisfied by any deterministic screen, including one
    that passes everything. Stage 2 'experimental lab confirmation or
    expert review' with no named protocol, panel, or rubric cannot be
    executed or checked at all (verifier pending)."""
    print()
    print("=== Exact vacuous-screen demonstration (integer arithmetic) ===")
    print("SYNTHETIC FIXTURE: the screens below are invented for this audit;")
    print("they demonstrate criterion behavior only and are not evidence")
    print("about any real submission or about Altman & Bourg (2018).")

    domain = list(range(-500, 501))  # 1001 exact integer inputs

    def screen_always_pass(x: int) -> bool:
        return True

    pass_screen = sum(1 for x in domain if screen_always_pass(x))
    pass_score = sum(1 for x in domain if x >= -500)
    print(f"[CHECK] Vacuous screen 'always pass': {pass_screen}/{len(domain)} "
          f"exact passes, {len(domain) - pass_screen} failures")
    print(f"[CHECK] Vacuous score 'x >= -500' (threshold at domain min): "
          f"{pass_score}/{len(domain)} exact passes, "
          f"{len(domain) - pass_score} failures")
    check("vacuous stage-1 screens pass 1001/1001 as literally written",
          pass_screen == len(domain) == 1001 and pass_score == len(domain),
          f"always-pass={pass_screen}, x>=-500={pass_score}, domain={len(domain)}")

    # 1000 distinct vacuous screens screen_k(x) := (x + k >= k - 500),
    # each exactly verified over 101 inputs.
    n_screens = 1000
    sample = list(range(-50, 51))
    screens_passing = sum(
        1 for k in range(n_screens)
        if all((x + k) >= (k - 500) for x in sample)
    )
    total_checks = n_screens * len(sample)
    print(f"[CHECK] Distinct vacuous screens screen_k(x):=(x+k>=k-500), "
          f"k=0..{n_screens - 1}: {screens_passing}/{n_screens} pass exactly "
          f"({total_checks} exact integer checks, 0 failures)")
    check("criteria admit >=1000 distinct content-free stage-1 'solutions'",
          screens_passing == n_screens == 1000,
          f"{screens_passing}/{n_screens} screens, {total_checks} checks")

    print()
    print("Interpretation: the source is, by title and bibliographic")
    print("identity, a grand-challenges-based research agenda for")
    print("scholarly communication and information science (Altman &")
    print("Bourg, 2018) -- a plural, field-level agenda, not a single")
    print("lab-confirmable hypothesis. The catalog stub converts it into")
    print("one tier3_hybrid_lab two-stage validation entry with no named")
    print("hypothesis, dataset, metric, threshold, lab protocol, or review")
    print("panel/rubric, and a pending verifier. The checks above show the")
    print("stub is simultaneously passable by vacuous artifacts")
    print("(1001/1001; 1000/1000 screens) and incapable of measuring")
    print("progress on the agenda's actual challenges.")


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    print(f"SOC-20284 spec audit -- DOI {DOI}")
    print(f"Mode: {'offline (catalog shard + SYNTHETIC FIXTURE)' if offline else 'live (Crossref + OpenAlex)'}")
    print()

    if offline:
        run_offline_catalog_checks()
    else:
        run_live()
    vacuous_screen_demonstration()

    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print()
    print(f"Checks: {passed}/{len(RESULTS)} PASS")
    if RESULTS and passed == len(RESULTS):
        print("OVERALL: PASS -- loophole demonstrated: research-agenda paper "
              "graded as a single tier3_hybrid_lab two-stage validation "
              "problem with no named hypothesis/dataset/metric/threshold/"
              "protocol/rubric and a pending verifier; vacuous screens "
              "pass (1001/1001, 1000/1000) while real agenda progress is "
              "unmeasurable by the stated criteria.")
        return 0
    print("OVERALL: FAIL -- demonstration did not fully succeed; see lines above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
