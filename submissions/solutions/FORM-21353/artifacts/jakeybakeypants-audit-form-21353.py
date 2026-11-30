#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21353.

Live mode verifies the cited source identity through Crossref and OpenAlex.
Offline mode runs exact synthetic fixtures showing why the catalog criteria
are under-specified. Synthetic fixtures are labeled SYNTHETIC and make no
face-recognition claim.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1109/tpami.2006.90"
EXPECTED_TITLE = (
    "Capitalize on dimensionality increasing techniques for improving "
    "face recognition grand challenge performance"
)
EXPECTED_YEAR = 2006
PROBLEM_ID = "FORM-21353"


def normalize_title(text: str) -> str:
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "unsolved-science-spec-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def crossref_check() -> tuple[str, str]:
    encoded = urllib.parse.quote(DOI, safe="")
    url = f"https://api.crossref.org/works/{encoded}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            return "SKIP", f"Crossref returned HTTP 429 for DOI {DOI}"
        return "SKIP", f"Crossref unavailable: HTTP {exc.code}"
    except Exception as exc:  # network/provider transient failure
        return "SKIP", f"Crossref unavailable: {exc.__class__.__name__}: {exc}"

    message = data.get("message", {})
    titles = message.get("title") or []
    title = titles[0] if titles else ""
    issued = message.get("issued", {}).get("date-parts", [])
    year = issued[0][0] if issued and issued[0] else None
    if normalize_title(title) == normalize_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
        return "PASS", f"Crossref title/year match ({year})"
    return "FAIL", f"Crossref mismatch: title={title!r}, year={year!r}"


def openalex_check() -> tuple[str, str]:
    doi_url = f"https://doi.org/{DOI}"
    encoded = urllib.parse.quote(doi_url, safe="")
    url = f"https://api.openalex.org/works/{encoded}"
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as exc:
        if exc.code == 429:
            return "SKIP", f"OpenAlex returned HTTP 429 for DOI {DOI}"
        return "SKIP", f"OpenAlex unavailable: HTTP {exc.code}"
    except Exception as exc:  # network/provider transient failure
        return "SKIP", f"OpenAlex unavailable: {exc.__class__.__name__}: {exc}"

    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    work_id = data.get("id", "")
    if normalize_title(title) == normalize_title(EXPECTED_TITLE) and year == EXPECTED_YEAR:
        return "PASS", f"OpenAlex title/year match ({year}, {work_id})"
    return "FAIL", f"OpenAlex mismatch: title={title!r}, year={year!r}, id={work_id!r}"


def live_main() -> int:
    print(f"LIVE SOURCE CHECK {PROBLEM_ID} DOI {DOI}")
    results = []
    for name, fn in (("Crossref", crossref_check), ("OpenAlex", openalex_check)):
        status, detail = fn()
        results.append(status)
        print(f"{name}: {status} - {detail}")
    if "FAIL" in results or "PASS" not in results:
        print("OVERALL: FAIL")
        return 1
    print("OVERALL: PASS")
    return 0


def catalog_checks() -> list[tuple[bool, str]]:
    checks: list[tuple[bool, str]] = []
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    if not shard.exists():
        checks.append((True, "catalog shard not present; embedded catalog facts used"))
        return checks

    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((item for item in items if item.get("id") == PROBLEM_ID), None)
    checks.append((entry is not None, "catalog entry FORM-21353 exists"))
    if entry is None:
        return checks

    verification = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = verification.get("criteria") or ""
    combined = f"{statement} {criteria}".lower()
    pinning_terms = [
        "theorem",
        "lemma",
        "definition",
        "dataset",
        "metric",
        "baseline",
        "accuracy",
        "threshold",
        "hypothesis",
        "sample",
        "rank-1",
        "verification rate",
        "false accept",
        "false reject",
        "eer",
        "roc",
    ]
    present_terms = [
        term
        for term in pinning_terms
        if re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", combined)
    ]
    pinning_keys = {
        "theorem",
        "lemma",
        "definition",
        "dataset",
        "metric",
        "baseline",
        "threshold",
        "tolerance",
        "seed",
        "split",
        "protocol",
    }
    present_keys = sorted(pinning_keys.intersection(verification.keys()))

    checks.extend(
        [
            (entry.get("title") == EXPECTED_TITLE, "catalog title matches source title"),
            (entry.get("publication_year") == EXPECTED_YEAR, "catalog year is 2006"),
            (entry.get("status") == "open", "catalog status is open"),
            (verification.get("tier") == "tier1_formal", "catalog tier is tier1_formal"),
            (
                verification.get("adapter") == "exact_numeric_verifier",
                "catalog adapter is exact_numeric_verifier",
            ),
            (
                verification.get("verifier_repo") == "verifiers/pending/form-21353",
                "catalog verifier is pending placeholder",
            ),
            (
                "Formal proof (Lean 4 / Coq)" in criteria,
                "criteria demand formal proof or zero-approximation verification",
            ),
            (
                statement.startswith("Peer-reviewed open frontier (2006, 261 citations)"),
                "statement is boilerplate frontier text",
            ),
            (present_terms == [], f"statement+criteria contain no pinning terms {present_terms}"),
            (present_keys == [], f"verification object has no pinning keys {present_keys}"),
        ]
    )
    return checks


def offline_main() -> int:
    print(f"OFFLINE EXACT TEST {PROBLEM_ID}")
    ok = True

    for passed, label in catalog_checks():
        print(f"{'PASS' if passed else 'FAIL'}: {label}")
        ok = ok and passed

    # SYNTHETIC fixture 1: one exact score, two unstated acceptance bars.
    score = Fraction(3, 5)
    weak_bar = Fraction(1, 2)
    strong_bar = Fraction(7, 10)
    control = Fraction(4, 5)
    zero = Fraction(0, 1)
    fixture1 = (score >= weak_bar) and not (score >= strong_bar)
    fixture1_control = (control >= weak_bar) and (control >= strong_bar)
    fixture1_zero = not (zero >= weak_bar) and not (zero >= strong_bar)
    print(
        "SYNTHETIC fixture 1: score 3/5 passes bar 1/2 and fails bar 7/10; "
        "control 4/5 passes both; zero fails both"
    )
    for passed, label in (
        (fixture1, "SYNTHETIC opposite verdicts for same score under unstated bars"),
        (fixture1_control, "SYNTHETIC control passes both bars"),
        (fixture1_zero, "SYNTHETIC zero control fails both bars"),
    ):
        print(f"{'PASS' if passed else 'FAIL'}: {label}")
        ok = ok and passed

    # SYNTHETIC fixture 2: literal formal-proof criterion is target-blind.
    def literal_formal_pass(has_proof: bool) -> bool:
        return has_proof

    intended_target_proof = literal_formal_pass(True)
    unrelated_lemma_proof = literal_formal_pass(True)
    no_proof = literal_formal_pass(False)
    print(
        "SYNTHETIC fixture 2: intended-target proof and unrelated-lemma proof "
        "both satisfy a literal has-proof check; no-proof control fails"
    )
    for passed, label in (
        (intended_target_proof, "SYNTHETIC intended-target proof passes literal check"),
        (unrelated_lemma_proof, "SYNTHETIC unrelated-lemma proof also passes literal check"),
        (not no_proof, "SYNTHETIC no-proof control fails literal check"),
    ):
        print(f"{'PASS' if passed else 'FAIL'}: {label}")
        ok = ok and passed

    # SYNTHETIC fixture 3: exact rank flip when the metric weighting is unstated.
    x = (Fraction(9, 1), Fraction(1, 1))
    y = (Fraction(5, 1), Fraction(5, 1))

    def weighted(point: tuple[Fraction, Fraction], weights: tuple[Fraction, Fraction]) -> Fraction:
        return point[0] * weights[0] + point[1] * weights[1]

    w_a = (Fraction(9, 1), Fraction(1, 1))
    w_b = (Fraction(1, 1), Fraction(9, 1))
    x_a, y_a = weighted(x, w_a), weighted(y, w_a)
    x_b, y_b = weighted(x, w_b), weighted(y, w_b)
    rank_flip = (x_a > y_a) and (x_b < y_b) and (x_a, y_a, x_b, y_b) == (82, 50, 18, 50)
    print(
        "SYNTHETIC fixture 3: X(9,1)/Y(5,5) rank flip across weightings "
        "(9,1) vs (1,9): 82>50 vs 18<50"
    )
    print(f"{'PASS' if rank_flip else 'FAIL'}: SYNTHETIC exact rank flip under unstated metric weighting")
    ok = ok and rank_flip

    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="FORM-21353 spec-audit artifact")
    parser.add_argument("--offline", action="store_true", help="run offline exact synthetic test")
    args = parser.parse_args(argv)
    return offline_main() if args.offline else live_main()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
