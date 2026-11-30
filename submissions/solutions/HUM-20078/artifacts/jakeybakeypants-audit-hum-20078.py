#!/usr/bin/env python3
"""Spec-audit artifact for HUM-20078.

Live mode verifies the DOI identity in Crossref and OpenAlex.
Offline mode verifies the catalog entry and demonstrates, with labeled
SYNTHETIC exact fixtures, that the current acceptance criteria admit
opposite verdicts because no hypothesis/metric/dataset/protocol/threshold
is pinned and the "lab confirmation or expert review" route is unresolved.

This artifact makes no claim about the philosophy argument itself.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1093/analys/anaf012"
EXPECTED_TITLE = "Starry, Starry ‘Right’: Or, What Is the New Open Question Argument?"
EXPECTED_YEAR = 2025
PROBLEM_ID = "HUM-20078"

ROOT = Path(__file__).resolve().parents[4]
CATALOG = ROOT / "web" / "data" / "shards" / "arts-humanities.json"


def norm(text: str) -> str:
    text = text.lower().replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def fetch_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks() -> bool:
    ok = True
    confirmed = 0
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{urllib.parse.quote(DOI, safe='')}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published-print", "published-online", "issued", "created"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        title_ok = norm(title) == norm(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        print(f"Crossref title: {title!r} match={title_ok}; year={year} match={year_ok}")
        if title_ok and year_ok:
            confirmed += 1
        else:
            ok = False
    except urllib.error.HTTPError as exc:
        print(f"Crossref SKIP: HTTP {exc.code}")
    except Exception as exc:  # network/API failure is a skip only if OpenAlex confirms
        print(f"Crossref SKIP: {type(exc).__name__}: {exc}")

    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        title_ok = norm(title) == norm(EXPECTED_TITLE)
        year_ok = year == EXPECTED_YEAR
        print(f"OpenAlex title: {title!r} match={title_ok}; year={year} match={year_ok}; id={data.get('id')}")
        if title_ok and year_ok:
            confirmed += 1
        else:
            ok = False
    except urllib.error.HTTPError as exc:
        print(f"OpenAlex SKIP: HTTP {exc.code}")
    except Exception as exc:
        print(f"OpenAlex SKIP: {type(exc).__name__}: {exc}")

    if confirmed == 0:
        ok = False
    print(f"Live providers confirming identity: {confirmed}")
    return ok


def load_problem():
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    raise AssertionError(f"{PROBLEM_ID} not found in {CATALOG}")


def offline_checks() -> bool:
    item = load_problem()
    ver = item.get("verification") or {}
    statement = item.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = f"{statement} {criteria}".lower()

    checks = []
    def check(name, cond):
        checks.append((name, bool(cond)))
        print(f"{'PASS' if cond else 'FAIL'}: {name}")

    check("catalog title matches", norm(item.get("title", "")) == norm(EXPECTED_TITLE))
    check("catalog status open", item.get("status") == "open")
    check("catalog year 2025", item.get("publication_year") == EXPECTED_YEAR)
    check("field is Philosophy", item.get("field") == "Philosophy")
    check("tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab")
    check("protocol_peer_review adapter", ver.get("adapter") == "protocol_peer_review")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/hum-20078")
    check("criteria require lab confirmation", "experimental lab confirmation" in criteria.lower())
    check("criteria contain expert-review disjunction", "or expert review" in criteria.lower())
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement and "Ready for anti-loophole formalization" in statement)

    pinning_terms = [
        "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
        "population", "sample size", "effect size", "p-value", "corpus",
        "argument reconstruction", "premise", "conclusion", "rubric",
    ]
    present = [t for t in pinning_terms if re.search(rf"\b{re.escape(t)}\b", text)]
    check(f"no pinning terms in statement+criteria (found={present})", not present)

    pinning_keys = {"hypothesis", "metric", "dataset", "protocol", "threshold", "assay", "population", "rubric"}
    check("no pinning keys in verification object", not (set(ver) & pinning_keys))

    # SYNTHETIC fixture 1: exact fractions show opposite verdicts under two
    # compliant threshold readings, because no threshold is pinned.
    screening = Fraction(7, 10)
    lab = Fraction(3, 5)
    lenient = screening >= Fraction(1, 2) and lab >= Fraction(1, 2)
    strict = screening >= Fraction(4, 5) and lab >= Fraction(3, 4)
    check("SYNTHETIC fixture: same scores pass lenient bars", lenient is True)
    check("SYNTHETIC fixture: same scores fail strict bars", strict is False)
    check("SYNTHETIC fixture: opposite verdicts demonstrated", lenient != strict)

    zero_lenient = Fraction(0, 1) >= Fraction(1, 2) and Fraction(0, 1) >= Fraction(1, 2)
    zero_strict = Fraction(0, 1) >= Fraction(4, 5) and Fraction(0, 1) >= Fraction(3, 4)
    check("SYNTHETIC zero control fails both readings", zero_lenient is False and zero_strict is False)

    # SYNTHETIC fixture 2: the unresolved "or" lets an expert-only
    # submission pass one reading and fail the lab-required reading.
    expert_only = {"expert_review": True, "lab_confirmation": False}
    or_reading = expert_only["expert_review"] or expert_only["lab_confirmation"]
    lab_required = expert_only["lab_confirmation"]
    check("SYNTHETIC fixture: expert-only passes OR-reading", or_reading is True)
    check("SYNTHETIC fixture: expert-only fails lab-required reading", lab_required is False)

    return all(v for _, v in checks)


def main() -> int:
    offline = "--offline" in sys.argv[1:]
    ok = offline_checks() if offline else live_checks()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
