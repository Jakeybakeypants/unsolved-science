#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-20793.

Live mode verifies the catalog source identity (DOI 10.1039/cs9912000441)
against Crossref and OpenAlex. Offline mode checks the catalog record and
uses clearly labeled SYNTHETIC exact-fraction fixtures to show that the
catalog entry's tier3_hybrid_lab criteria do not determine a unique verdict.
The synthetic fixtures are not catalyst data and make no experimental claim.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-20793"
EXPECTED_TITLE = "Supported metal catalysts: some unsolved problems"
EXPECTED_YEAR = 1991
DOI = "10.1039/cs9912000441"
EXPECTED_CRITERIA = (
    "Two-stage validation: reproducible in-silico / analytical screening "
    "followed by experimental lab confirmation or expert review."
)

CHECKS: list[tuple[str, bool, str]] = []


def record_check(name: str, ok: bool, detail: str = "") -> None:
    CHECKS.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    suffix = f" — {detail}" if detail else ""
    print(f"[{status}] {name}{suffix}")


def normalize_title(text: str) -> str:
    text = text.casefold().strip()
    text = re.sub(r"\s+", " ", text)
    return text.rstrip(".")


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (Python stdlib)",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def crossref_years(message: dict) -> list[int]:
    years: list[int] = []
    for key in ("published-print", "published-online", "published", "issued", "created"):
        value = message.get(key)
        if isinstance(value, dict):
            parts = value.get("date-parts")
            if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
                try:
                    years.append(int(parts[0][0]))
                except (TypeError, ValueError):
                    pass
    return years


def check_crossref() -> str:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"[SKIP] Crossref HTTP {exc.code} for DOI {DOI}")
            return "skip"
        print(f"[FAIL] Crossref HTTP {exc.code} for DOI {DOI}")
        return "fail"
    except Exception as exc:  # network/JSON errors are reported, not hidden
        print(f"[FAIL] Crossref lookup failed: {exc!r}")
        return "fail"

    message = data.get("message", {}) if isinstance(data, dict) else {}
    titles = message.get("title") or []
    title = titles[0] if titles else ""
    years = crossref_years(message)
    title_ok = normalize_title(str(title)) == normalize_title(EXPECTED_TITLE)
    year_ok = EXPECTED_YEAR in years
    if title_ok and year_ok:
        print(f"[PASS] Crossref exact title and year {EXPECTED_YEAR} for DOI {DOI} (years={years})")
        return "confirm"
    print(f"[FAIL] Crossref mismatch: title={title!r}, years={years}")
    return "fail"


def check_openalex() -> str:
    # OpenAlex accepts a DOI URL as the work identifier.
    url = "https://api.openalex.org/works/https://doi.org/" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code in (404, 429):
            print(f"[SKIP] OpenAlex HTTP {exc.code} for DOI {DOI}")
            return "skip"
        print(f"[FAIL] OpenAlex HTTP {exc.code} for DOI {DOI}")
        return "fail"
    except Exception as exc:
        print(f"[FAIL] OpenAlex lookup failed: {exc!r}")
        return "fail"

    title = data.get("title") or data.get("display_name") or ""
    year = data.get("publication_year")
    work_id = data.get("id", "")
    title_ok = normalize_title(str(title)) == normalize_title(EXPECTED_TITLE)
    year_ok = year == EXPECTED_YEAR
    if title_ok and year_ok:
        print(f"[PASS] OpenAlex exact title and year {EXPECTED_YEAR} for DOI {DOI} ({work_id})")
        return "confirm"
    print(f"[FAIL] OpenAlex mismatch: title={title!r}, year={year!r}, id={work_id!r}")
    return "fail"


def live() -> int:
    results = [check_crossref(), check_openalex()]
    confirmed = results.count("confirm")
    skipped = results.count("skip")
    failed = results.count("fail")
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} (confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


def repo_root() -> Path:
    # .../submissions/solutions/PHYS-20793/artifacts/<this file>
    return Path(__file__).resolve().parents[4]


def load_record() -> dict:
    shard = repo_root() / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    raise SystemExit(f"{PROBLEM_ID} not found in {shard}")


def passes_both(scores: tuple[Fraction, Fraction], bars: tuple[Fraction, Fraction]) -> bool:
    return scores[0] >= bars[0] and scores[1] >= bars[1]


def offline() -> int:
    rec = load_record()
    verification = rec.get("verification") or {}
    statement = str(rec.get("statement", ""))
    criteria = str(verification.get("criteria", ""))
    combined = f"{statement} {criteria}".casefold()
    sources = rec.get("sources") or []
    source_url = sources[0].get("url", "") if sources else ""

    record_check("catalog id", rec.get("id") == PROBLEM_ID, str(rec.get("id")))
    record_check("catalog title", rec.get("title") == EXPECTED_TITLE, str(rec.get("title")))
    record_check("catalog year", rec.get("publication_year") == EXPECTED_YEAR, str(rec.get("publication_year")))
    record_check("catalog status open", rec.get("status") == "open", str(rec.get("status")))
    record_check(
        "catalog flags community audit needed",
        rec.get("spec_audit") == "community_audit_needed",
        str(rec.get("spec_audit")),
    )
    record_check("source DOI URL", source_url == f"https://doi.org/{DOI}", source_url)
    record_check("tier is tier3_hybrid_lab", verification.get("tier") == "tier3_hybrid_lab", str(verification.get("tier")))
    record_check(
        "adapter is protocol_peer_review",
        verification.get("adapter") == "protocol_peer_review",
        str(verification.get("adapter")),
    )
    record_check(
        "verifier is pending",
        verification.get("verifier_repo") == "verifiers/pending/phys-20793",
        str(verification.get("verifier_repo")),
    )
    record_check("criteria text is the generic two-stage text", criteria == EXPECTED_CRITERIA, criteria)
    record_check(
        "verification object has only generic keys",
        set(verification.keys()) == {"tier", "adapter", "verifier_repo", "criteria", "compute_runs_on"},
        ",".join(sorted(verification.keys())),
    )

    absent_terms = [
        "catalyst",
        "metal",
        "support",
        "hypothesis",
        "claim",
        "metric",
        "dataset",
        "materials system",
        "sample size",
        "measurement",
        "threshold",
        "pass bar",
        "protocol",
        "baseline",
        "seed",
        "weighting",
        "effect size",
        "control group",
        "assay",
        "tolerance",
        "endpoint",
        "significance",
    ]
    present = [term for term in absent_terms if term in combined]
    record_check(
        "statement+criteria pin no claim/metric/materials/pass-bar terms",
        present == [],
        f"present={present}",
    )

    # SYNTHETIC fixtures: exact fractions only; not catalyst measurements.
    print("SYNTHETIC exact-fraction fixtures (not experimental data):")
    scores = (Fraction(7, 10), Fraction(3, 5))
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    record_check(
        "SYNTHETIC stage scores pass lenient unstated bars",
        passes_both(scores, lenient),
        f"scores={scores}, bars={lenient}",
    )
    record_check(
        "SYNTHETIC same stage scores fail strict unstated bars",
        not passes_both(scores, strict),
        f"scores={scores}, bars={strict}",
    )
    record_check(
        "SYNTHETIC high control passes both bar sets",
        passes_both((Fraction(9, 10), Fraction(9, 10)), lenient)
        and passes_both((Fraction(9, 10), Fraction(9, 10)), strict),
    )
    record_check(
        "SYNTHETIC zero control fails both bar sets",
        not passes_both((Fraction(0), Fraction(0)), lenient)
        and not passes_both((Fraction(0), Fraction(0)), strict),
    )

    screening = Fraction(1)
    lab = Fraction(0)
    expert = Fraction(1)
    bar = Fraction(1, 2)
    or_reading = screening >= bar and (lab >= bar or expert >= bar)
    lab_required = screening >= bar and lab >= bar
    record_check(
        "SYNTHETIC expert-only package passes OR-reading",
        or_reading,
        f"screening={screening}, lab={lab}, expert={expert}",
    )
    record_check(
        "SYNTHETIC expert-only package fails lab-required reading",
        not lab_required,
        f"screening={screening}, lab={lab}, expert={expert}",
    )

    x = (9, 1)
    y = (5, 5)
    x_w1 = 9 * x[0] + 1 * x[1]
    y_w1 = 9 * y[0] + 1 * y[1]
    x_w2 = 1 * x[0] + 9 * x[1]
    y_w2 = 1 * y[0] + 9 * y[1]
    record_check(
        "SYNTHETIC stage-weighting rank flip (9,1)",
        x_w1 > y_w1,
        f"X={x_w1}, Y={y_w1}",
    )
    record_check(
        "SYNTHETIC stage-weighting rank flip (1,9)",
        x_w2 < y_w2,
        f"X={x_w2}, Y={y_w2}",
    )

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    total = len(CHECKS)
    ok = passed == total
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({passed}/{total} checks)")
    return 0 if ok else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="PHYS-20793 spec-audit artifact")
    parser.add_argument("--offline", action="store_true", help="run catalog + synthetic exact tests only")
    args = parser.parse_args()
    return offline() if args.offline else live()


if __name__ == "__main__":
    raise SystemExit(main())
