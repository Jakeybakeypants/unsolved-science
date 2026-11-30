#!/usr/bin/env python3.12
"""
Spec audit artifact for FORM-20512 — 1-Bend 3-D Orthogonal Box-Drawings.

This script audits the CATALOG entry, not the drawing theorems
themselves. The source paper (DOI 10.7155/jgaa.00034, 2001) is titled
"1-Bend 3-D Orthogonal Box-Drawings: Two Open Problems Solved" — its
title states the two problems are solved. The catalog nevertheless
lists FORM-20512 as status "open" with a tier1_formal criterion
inviting a formal proof, while its statement names neither of the two
problems, no graph class, and no bend/orthogonality/box-drawing
definitions.

Live mode (default): verifies the source identity against Crossref
and OpenAlex, then runs the offline checks.
Offline mode (--offline): no network; checks the catalog text and
demonstrates with a clearly labeled SYNTHETIC fixture that the
criterion as written admits both a re-proof of a solved result and a
proof of an unrelated variant, because it names no target.

All synthetic claims are fixtures invented for this audit. They are
not drawing theorems and prove nothing about box-drawings; they prove
the acceptance criterion as written does not distinguish targets.
Credit: the 2001 source authors solved the two problems; this audit
claims no drawing result.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import urllib.request

DOI = "10.7155/jgaa.00034"
EXPECTED_TITLE = "1-Bend 3-D Orthogonal Box-Drawings: Two Open Problems Solved"
EXPECTED_YEAR = 2001
USER_AGENT = "UnsolvedScience-Audit/1.0 (Jakeybakeypants; Python urllib; spec-audit FORM-20512)"


def normalize_title(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw)


def live_checks() -> bool:
    ok = True
    print("=== LIVE SOURCE CHECKS ===")
    # Crossref
    crossref_url = f"https://api.crossref.org/works/{DOI}"
    cr_title, cr_year = "", None
    try:
        cr = fetch_json(crossref_url)
        msg = cr.get("message", {})
        titles = msg.get("title") or []
        cr_title = titles[0] if titles else ""
        for key in ("issued", "published", "published-print", "published-online", "created"):
            dp = (msg.get(key) or {}).get("date-parts")
            if dp and dp[0] and dp[0][0]:
                cr_year = int(dp[0][0])
                break
        print(f"Crossref URL: {crossref_url}")
        print(f"Crossref title: {cr_title!r}")
        print(f"Crossref year: {cr_year}")
        if normalize_title(cr_title) == normalize_title(EXPECTED_TITLE):
            print("PASS: Crossref title matches expected title")
        else:
            print("FAIL: Crossref title does not match expected title")
            ok = False
        if "two open problems solved" in normalize_title(cr_title):
            print('PASS: Crossref title contains "Two Open Problems Solved"')
        else:
            print('FAIL: Crossref title does not contain "Two Open Problems Solved"')
            ok = False
        if cr_year == EXPECTED_YEAR:
            print("PASS: Crossref year == 2001")
        else:
            print(f"FAIL: Crossref year {cr_year} != 2001")
            ok = False
    except Exception as exc:  # noqa: BLE001 - report blocker verbatim
        print(f"FAIL: Crossref fetch failed: {exc!r}")
        ok = False

    # OpenAlex
    openalex_url = f"https://api.openalex.org/works/https://doi.org/{DOI}"
    try:
        oa = fetch_json(openalex_url)
        oa_title = oa.get("display_name") or oa.get("title") or ""
        oa_year = oa.get("publication_year")
        print(f"OpenAlex URL: {openalex_url}")
        print(f"OpenAlex title: {oa_title!r}")
        print(f"OpenAlex year: {oa_year}")
        if normalize_title(oa_title) == normalize_title(EXPECTED_TITLE):
            print("PASS: OpenAlex title matches expected title")
        else:
            print("FAIL: OpenAlex title does not match expected title")
            ok = False
        if "two open problems solved" in normalize_title(oa_title):
            print('PASS: OpenAlex title contains "Two Open Problems Solved"')
        else:
            print('FAIL: OpenAlex title does not contain "Two Open Problems Solved"')
            ok = False
        if oa_year == EXPECTED_YEAR:
            print("PASS: OpenAlex year == 2001")
        else:
            print(f"FAIL: OpenAlex year {oa_year} != 2001")
            ok = False
        if cr_title and oa_title and normalize_title(cr_title) == normalize_title(oa_title):
            print("PASS: Crossref and OpenAlex titles agree")
        elif cr_title and oa_title:
            print("FAIL: Crossref and OpenAlex titles disagree")
            ok = False
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: OpenAlex fetch failed: {exc!r}")
        ok = False

    return ok


def find_catalog() -> pathlib.Path:
    here = pathlib.Path(__file__).resolve()
    # submissions/solutions/FORM-20512/artifacts/<this file> -> repo root is parents[4]
    candidates = []
    try:
        candidates.append(here.parents[4] / "web" / "data" / "shards" / "formal-sciences.json")
    except Exception:
        pass
    candidates.append(pathlib.Path.cwd() / "web" / "data" / "shards" / "formal-sciences.json")
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(f"Catalog shard not found; tried: {[str(c) for c in candidates]}")


def offline_checks() -> bool:
    ok = True
    print("=== OFFLINE CATALOG CHECKS (no network) ===")
    catalog_path = find_catalog()
    print(f"Catalog: {catalog_path}")
    data = json.loads(catalog_path.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", [])
    entry = next((x for x in items if x.get("id") == "FORM-20512"), None)
    if entry is None:
        print("FAIL: FORM-20512 not found in catalog")
        return False
    title = entry.get("title") or ""
    status = entry.get("status") or ""
    print(f"PASS: Found catalog entry FORM-20512: {title!r} status={status!r}")

    verification = entry.get("verification") or {}
    criteria = verification.get("criteria") or ""
    statement = entry.get("statement") or ""
    verifier_repo = verification.get("verifier_repo") or ""
    print(f"Criteria: {criteria!r}")
    print(f"Statement: {statement!r}")
    print(f"Verifier: {verifier_repo!r}")
    print(f"Tier/adapter: {verification.get('tier')} / {verification.get('adapter')}")

    # (a) catalog title contains "Solved"
    if "solved" in title.lower():
        print('PASS: (a) catalog title contains "Solved"')
    else:
        print('FAIL: (a) catalog title does not contain "Solved"')
        ok = False
    if "two open problems solved" in title.lower():
        print('PASS: (a) catalog title contains "Two Open Problems Solved"')
    else:
        print('FAIL: (a) catalog title does not contain "Two Open Problems Solved"')
        ok = False

    # (b) catalog status is "open" despite Solved title (mismatch)
    if status == "open":
        print('PASS: (b) catalog status is "open" (mismatch with Solved title confirmed)')
    else:
        print(f'FAIL: (b) catalog status is {status!r}, expected "open" for this audit premise')
        ok = False

    # (c) statement lacks theorem/graph/bend definitions.
    # Transparent structural checks:
    #  c1: no pinning keys anywhere in entry/verification
    pin_keys = {
        "theorem", "theorems", "graph_class", "bend_definition",
        "orthogonality", "box_drawing", "target", "targets",
        "problem_1", "problem_2", "definitions",
    }
    entry_keys = set(entry.keys()) | set(verification.keys())
    present_pins = sorted(pin_keys & entry_keys)
    if not present_pins:
        print(f"PASS: (c1) no pinning keys {sorted(pin_keys)} in entry/verification keys {sorted(entry_keys)}")
    else:
        print(f"FAIL: (c1) pinning keys present: {present_pins}")
        ok = False

    #  c2: statement+criteria contain none of the explicit definition tokens.
    # Title contains "Bend"/"Box-Drawings" but statement/criteria must define them to be checkable.
    definition_tokens = ["theorem", "vertex", "vertices", "edge", "graph class", "orthogonal", "bend", "box-drawing", "box drawing"]
    combined = (statement + " " + criteria).lower()
    found_tokens = [t for t in definition_tokens if t in combined]
    if not found_tokens:
        print(f"PASS: (c2) statement+criteria contain none of {definition_tokens} (no definitions given)")
    else:
        print(f"FAIL: (c2) statement+criteria contain definition token(s): {found_tokens}")
        ok = False

    #  c3: statement names neither of the two problems (no enumeration).
    enum_tokens = ["problem 1", "problem 2", "theorem 1", "theorem 2", "first problem", "second problem"]
    found_enum = [t for t in enum_tokens if t in combined]
    if not found_enum:
        print(f"PASS: (c3) statement+criteria enumerate neither problem (none of {enum_tokens})")
    else:
        print(f"FAIL: (c3) statement+criteria enumerate: {found_enum}")
        ok = False

    # (d) verifier is pending
    if "pending" in verifier_repo.lower():
        print(f"PASS: (d) verifier is pending: {verifier_repo!r}")
    else:
        print(f"FAIL: (d) verifier is not pending: {verifier_repo!r}")
        ok = False

    # (e) criteria invite formal proof
    if "formal proof" in criteria.lower():
        print('PASS: (e) criteria mention "Formal proof"')
    else:
        print('FAIL: (e) criteria do not mention formal proof')
        ok = False

    # --- Synthetic demonstration: two distinct toy claims both pass as written ---
    print("=== SYNTHETIC FIXTURE: target-blind criterion (SYNTHETIC, not drawing theorems) ===")
    print("SYNTHETIC claims (invented for audit only; neither is a real box-drawing result):")

    # Criterion as written, formalized exactly from catalog text:
    #   pass(claim) <=> (is_formal_proof OR is_exact_numeric) AND reproducible_pr
    # Note: the predicate references NO target theorem/graph/bend definition,
    # because (c1)-(c3) show the catalog names none. Target identity is therefore
    # ignored by the written criterion.
    def passes_as_written(is_formal_proof: bool, is_exact_numeric: bool, reproducible_pr: bool) -> bool:
        return (is_formal_proof or is_exact_numeric) and reproducible_pr

    # SYNTHETIC Claim X: re-proof of a 2001 solved result (synthetic restatement).
    claim_x = {
        "label": "SYNTHETIC Claim X: re-proof of 2001 solved result (synthetic restatement)",
        "target": "SYNTHETIC-TARGET-SOLVED-2001",
        "is_formal_proof": True,
        "is_exact_numeric": False,
        "reproducible_pr": True,
    }
    # SYNTHETIC Claim Y: proof of an unrelated drawing variant (synthetic).
    claim_y = {
        "label": "SYNTHETIC Claim Y: proof of unrelated drawing variant (synthetic)",
        "target": "SYNTHETIC-TARGET-UNRELATED-VARIANT",
        "is_formal_proof": True,
        "is_exact_numeric": False,
        "reproducible_pr": True,
    }
    # SYNTHETIC Claim Z: exact-numeric variant (synthetic), also allowed by "or".
    claim_z = {
        "label": "SYNTHETIC Claim Z: exact numeric check on synthetic variant",
        "target": "SYNTHETIC-TARGET-EXACT-VARIANT",
        "is_formal_proof": False,
        "is_exact_numeric": True,
        "reproducible_pr": True,
    }
    for claim in (claim_x, claim_y, claim_z):
        verdict = passes_as_written(
            claim["is_formal_proof"], claim["is_exact_numeric"], claim["reproducible_pr"]
        )
        print(f"  {claim['label']}")
        print(f"    target={claim['target']} formal={claim['is_formal_proof']} "
              f"exact={claim['is_exact_numeric']} pr={claim['reproducible_pr']} -> pass_as_written={verdict}")

    # Exact assertions: claims are distinct targets, yet all pass.
    assert claim_x["target"] != claim_y["target"]
    assert claim_x["target"] != claim_z["target"]
    assert claim_y["target"] != claim_z["target"]
    x_pass = passes_as_written(claim_x["is_formal_proof"], claim_x["is_exact_numeric"], claim_x["reproducible_pr"])
    y_pass = passes_as_written(claim_y["is_formal_proof"], claim_y["is_exact_numeric"], claim_y["reproducible_pr"])
    z_pass = passes_as_written(claim_z["is_formal_proof"], claim_z["is_exact_numeric"], claim_z["reproducible_pr"])
    # Negative control: a non-proof, non-exact claim must fail, showing predicate is not vacuous-true.
    control_pass = passes_as_written(False, False, True)
    print(f"  SYNTHETIC control (no proof, no exact check) -> pass_as_written={control_pass} (must be False)")

    if x_pass and y_pass and z_pass and not control_pass:
        print("PASS: SYNTHETIC distinct targets (solved re-proof, unrelated variant, exact variant) "
              "ALL pass the criterion as written, while the no-proof control fails -> "
              "criterion checks proof *form* but no named target, so it cannot distinguish "
              "re-solving 2001 results from proving something else")
    else:
        print("FAIL: SYNTHETIC target-blind demonstration did not hold")
        ok = False

    print("NOTE: Synthetic fixtures prove only that the catalog criterion is target-blind; "
          "they make no claim about real 1-bend 3-D orthogonal box-drawings. "
          "Finite/catalog-text checks do not prove or disprove any drawing theorem.")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description="FORM-20512 spec audit artifact")
    parser.add_argument("--offline", action="store_true", help="Skip network; run offline checks only")
    args = parser.parse_args()

    if args.offline:
        print("Mode: OFFLINE (no network)")
        ok = offline_checks()
        print("OVERALL: PASS" if ok else "OVERALL: FAIL")
        return 0 if ok else 1

    print("Mode: LIVE (Crossref + OpenAlex, then offline checks)")
    live_ok = live_checks()
    offline_ok = offline_checks()
    ok = live_ok and offline_ok
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
