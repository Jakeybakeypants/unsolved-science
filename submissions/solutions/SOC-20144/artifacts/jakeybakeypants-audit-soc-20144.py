#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20144.

Problem: "Socially assistive robotics [Grand Challenges of Robotics]"
(DOI 10.1109/mra.2007.339605, Tapus, Mataric & Scassellati, 2007).

Claim audited: the catalog grades this grand-challenges agenda article as
tier1_formal / exact_numeric_verifier, requiring a "Formal proof (Lean 4 /
Coq) or exact algebraic/numeric verification with zero approximation", yet
the entry names no theorem, robot platform, task, population, or metric to
prove or verify, and the verifier is pending. The acceptance criterion is
therefore target-blind: it cannot distinguish a relevant result from an
irrelevant one, and any empirical success rate flips verdicts depending on
an unstated threshold.

Modes:
  (default)  Live source check via Crossref + OpenAlex (network required).
  --offline  Exact catalog checks + labeled SYNTHETIC fixtures (no network).

Python 3.12 standard library only. Deterministic. Exit 0 iff OVERALL: PASS.
"""

import argparse
import json
import sys
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1109/mra.2007.339605"
EXPECTED_YEAR = 2007
TITLE_NEEDLE = "socially assistive robotics"
USER_AGENT = "muse-unsolved-science-audit/1.0 (mailto:noreply@example.com)"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    status = "PASS" if ok else "FAIL"
    suffix = f" -- {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def run_live():
    print(f"Live source check for DOI {DOI}")
    crossref_title = None
    crossref_year = None
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = msg.get("title") or []
        crossref_title = titles[0] if titles else ""
        parts = (msg.get("issued") or {}).get("date-parts") or [[None]]
        crossref_year = parts[0][0]
        check(
            "Crossref title matches catalog title",
            TITLE_NEEDLE in crossref_title.lower(),
            repr(crossref_title),
        )
        check(
            "Crossref year == 2007",
            crossref_year == EXPECTED_YEAR,
            f"year={crossref_year}",
        )
    except Exception as exc:  # network/API failure must fail loudly
        check("Crossref fetch", False, f"{type(exc).__name__}: {exc}")

    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        oa_title = work.get("title") or ""
        oa_year = work.get("publication_year")
        authors = [
            a["author"]["display_name"] for a in work.get("authorships", [])
        ]
        check(
            "OpenAlex title matches catalog title",
            TITLE_NEEDLE in oa_title.lower(),
            repr(oa_title),
        )
        check("OpenAlex year == 2007", oa_year == EXPECTED_YEAR, f"year={oa_year}")
        check(
            "OpenAlex id present",
            bool(work.get("id")),
            f"id={work.get('id')} authors={authors}",
        )
        if crossref_title:
            check(
                "Crossref and OpenAlex titles agree",
                crossref_title.lower() == oa_title.lower(),
                f"crossref={crossref_title!r} openalex={oa_title!r}",
            )
    except Exception as exc:
        check("OpenAlex fetch", False, f"{type(exc).__name__}: {exc}")


def load_catalog_entry():
    """Find SOC-20144 in the social-sciences shard, offline."""
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "web/data/shards/social-sciences.json",
        Path.cwd() / "web/data/shards/social-sciences.json",
    ]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("problems", [])
            for item in items:
                if item.get("id") == "SOC-20144":
                    return item
    return None


def run_offline():
    print("Offline exact test for SOC-20144 (no network)")
    entry = load_catalog_entry()
    if not check("Catalog entry SOC-20144 found in shard", entry is not None):
        return

    title = entry.get("title", "")
    statement = entry.get("statement", "")
    verification = entry.get("verification", {})
    criteria = verification.get("criteria", "")
    combined = f"{statement} {criteria}".lower()

    check(
        "(a) Catalog title is a Grand Challenges agenda title",
        "Grand Challenges" in title,
        repr(title),
    )
    check(
        "(b) Verification tier is tier1_formal",
        verification.get("tier") == "tier1_formal",
        f"tier={verification.get('tier')} adapter={verification.get('adapter')}",
    )
    check(
        "(c) Criteria demand a formal proof / zero-approximation check",
        "Formal proof" in criteria and "zero approximation" in criteria,
        repr(criteria),
    )
    absent_terms = [
        "theorem",
        "lemma",
        "platform",
        "task",
        "metric",
        "population",
        "hypothesis",
        "dataset",
        "success rate",
        "accuracy",
    ]
    present = [t for t in absent_terms if t in combined]
    check(
        "(d) Statement+criteria name no theorem/platform/task/metric/"
        "population/hypothesis/dataset to prove or verify",
        present == [],
        f"unexpected terms present: {present}",
    )
    check(
        "(e) Verifier is pending (nothing machine-checks the criterion)",
        verification.get("verifier_repo") == "verifiers/pending/soc-20144",
        f"verifier_repo={verification.get('verifier_repo')}",
    )
    check(
        "(f) Entry is open and flagged community_audit_needed",
        entry.get("status") == "open"
        and entry.get("spec_audit") == "community_audit_needed",
        f"status={entry.get('status')} spec_audit={entry.get('spec_audit')}",
    )

    # --- SYNTHETIC fixture 1 (labeled synthetic; not robot data) ---
    # One fixed empirical result: a robot succeeds in 7 of 10 trials.
    # The catalog names no threshold, so two reasonable readings of
    # "exact verification" give opposite verdicts on identical evidence.
    rate = Fraction(7, 10)
    lenient = Fraction(3, 5)   # pass if success rate >= 60%
    strict = Fraction(4, 5)    # pass if success rate >= 80%
    verdict_lenient = rate >= lenient
    verdict_strict = rate >= strict
    print(
        f"SYNTHETIC fixture 1: rate={rate} lenient(>={lenient})={verdict_lenient} "
        f"strict(>={strict})={verdict_strict}"
    )
    check(
        "(g) SYNTHETIC: same evidence flips verdict under two unstated "
        "thresholds (criterion underdetermined)",
        verdict_lenient is True and verdict_strict is False,
        f"rate={rate}",
    )

    # --- SYNTHETIC fixture 2 (labeled synthetic; not proofs) ---
    # The criteria accept "a formal proof" without naming any statement.
    # Under the text as written, a proof of an unrelated identity and a
    # proof about assistive robotics are indistinguishable; only the
    # absence of any proof fails. The criterion is target-blind.
    def passes_as_written(claim):
        return claim["has_formal_proof"] is True

    claims = {
        "X_unrelated_identity_proof": {"has_formal_proof": True},
        "Y_assistive_robotics_proof": {"has_formal_proof": True},
        "Z_empirical_study_no_proof": {"has_formal_proof": False},
    }
    verdicts = {k: passes_as_written(v) for k, v in claims.items()}
    print(f"SYNTHETIC fixture 2 verdicts as written: {verdicts}")
    check(
        "(h) SYNTHETIC: unrelated proof and on-topic proof both pass as "
        "written; empirical study fails (target-blind criterion)",
        verdicts["X_unrelated_identity_proof"] is True
        and verdicts["Y_assistive_robotics_proof"] is True
        and verdicts["Z_empirical_study_no_proof"] is False,
        str(verdicts),
    )

    # --- SYNTHETIC fixture 3: finite-sample rates are never exact ---
    # "Zero approximation" cannot be met by any finite trial count: the
    # observed rate k/n is exact arithmetic on the sample, but the true
    # rate it estimates carries nonzero uncertainty. Two different exact
    # sample rates straddle any interior threshold.
    threshold = Fraction(705, 1000)
    rate_a = Fraction(7, 10)      # 700/1000 < threshold
    rate_b = Fraction(71, 100)    # 710/1000 > threshold
    print(
        f"SYNTHETIC fixture 3: threshold={threshold} "
        f"rate_a={rate_a} pass={rate_a >= threshold} "
        f"rate_b={rate_b} pass={rate_b >= threshold}"
    )
    check(
        "(i) SYNTHETIC: adjacent exact sample rates straddle a threshold, "
        "so 'zero approximation' verdicts hinge on unstated precision",
        (rate_a >= threshold) is False and (rate_b >= threshold) is True,
        f"threshold={threshold}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="run offline exact test only (no network)",
    )
    args = parser.parse_args()

    if args.offline:
        run_offline()
    else:
        run_live()

    overall = all(RESULTS) and len(RESULTS) > 0
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
