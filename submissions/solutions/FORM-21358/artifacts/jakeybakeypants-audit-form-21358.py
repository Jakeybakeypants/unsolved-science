#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21358.

Catalog entry: "Open innovation in the face of the COVID-19 grand
challenge: insights from the Pan-European hackathon 'EUvsVirus'"
(2021, DOI 10.1111/radm.12456), graded tier1_formal /
exact_numeric_verifier with criteria demanding a formal proof or
exact algebraic/numeric verification.

This artifact:
1. Live (default): verifies the source identity against Crossref
   and OpenAlex (title match + publication year 2021). A provider
   returning HTTP 429 or an error is treated as SKIP; at least one
   provider must confirm.
2. Offline (--offline): checks the catalog entry itself (tier,
   adapter, pending verifier, boilerplate statement, zero pinning
   keys, criteria naming no theorem/statement/proof target) and
   demonstrates, with exact synthetic fixtures (labeled SYNTHETIC),
   that the written criteria give opposite verdicts under unstated
   pass bars and are target-blind.

Standard library only. Deterministic. No claim about open
innovation, hackathons, or COVID-19 is made.
"""
import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1111/radm.12456"
EXPECTED_YEAR = 2021
EXPECTED_TITLE_FRAGMENTS = ("open innovation", "covid", "hackathon", "euvsvirus")
PROBLEM_ID = "FORM-21358"
SHARD = Path(__file__).resolve().parents[4] / "web" / "data" / "shards" / "formal-sciences.json"


def _get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _title_ok(title):
    t = (title or "").lower().replace("\u2010", "-").replace("\u2011", "-")
    return all(frag in t for frag in EXPECTED_TITLE_FRAGMENTS)


def live_check():
    confirmed = 0
    # Crossref
    try:
        data = _get_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = None
        for key in ("published-print", "published-online", "issued"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        ok = _title_ok(title) and year == EXPECTED_YEAR
        print(f"Crossref: title={title!r} year={year} -> {'PASS' if ok else 'FAIL'}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        print(f"Crossref: HTTP {e.code} -> SKIP")
    except Exception as e:
        print(f"Crossref: {type(e).__name__} -> SKIP")
    # OpenAlex
    try:
        data = _get_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok = _title_ok(title) and year == EXPECTED_YEAR
        print(f"OpenAlex: id={data.get('id')} title={title!r} year={year} -> {'PASS' if ok else 'FAIL'}")
        confirmed += 1 if ok else 0
    except urllib.error.HTTPError as e:
        print(f"OpenAlex: HTTP {e.code} -> SKIP")
    except Exception as e:
        print(f"OpenAlex: {type(e).__name__} -> SKIP")
    ok = confirmed >= 1
    print(f"Live source check: {confirmed} provider(s) confirmed -> {'PASS' if ok else 'FAIL'}")
    return ok


def load_entry():
    data = json.loads(SHARD.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in shard")


def offline_check():
    ok = True
    entry = load_entry()
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""

    def chk(name, cond):
        nonlocal ok
        print(f"catalog[{name}]: {'PASS' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    chk("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    chk("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    chk("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/form-21358")
    pinning_keys = {"theorem", "statement_formal", "proof_target", "hypothesis",
                    "dataset", "metric", "tolerance", "bound", "definition",
                    "assumptions", "encoding", "proof_system"}
    chk("verification has zero pinning keys", not (pinning_keys & set(ver.keys())))
    chk("statement is boilerplate (no theorem/target named)",
        "Peer-reviewed open frontier" in statement)
    text = (statement + " " + criteria).lower()
    pinning_terms = ("theorem", "lemma", "definition", "hypothesis", "assumption",
                     "dataset", "metric", "tolerance", "bound", "inequality",
                     "encoding", "hackathon", "innovation", "covid")
    named = [t for t in pinning_terms if t in text]
    chk("statement+criteria name no pinning term", not named)
    if named:
        print(f"  named terms: {named}")

    # SYNTHETIC fixtures (labeled synthetic; exact fractions).
    print("SYNTHETIC fixtures (exact, labeled synthetic):")
    score = Fraction(3, 5)
    lenient, strict = Fraction(1, 2), Fraction(7, 10)
    flip = (score >= lenient) and (score < strict)
    print(f"  score 3/5 passes bar 1/2, fails bar 7/10 (opposite verdicts): {'PASS' if flip else 'FAIL'}")
    ok = ok and flip
    control_hi = Fraction(4, 5)
    both = (control_hi >= lenient) and (control_hi >= strict)
    print(f"  control 4/5 passes both bars: {'PASS' if both else 'FAIL'}")
    ok = ok and both
    # Target-blindness: literal criterion "a formal proof was submitted"
    # cannot distinguish a proof of an intended target from a proof of
    # an unrelated lemma, because no target is pinned.
    intended_proof_submitted = True
    unrelated_proof_submitted = True
    no_proof_submitted = False
    blind = (intended_proof_submitted == unrelated_proof_submitted) and not no_proof_submitted
    print(f"  unrelated-lemma proof passes literal criterion like intended-target proof (target-blind): {'PASS' if blind else 'FAIL'}")
    ok = ok and blind
    # Rank flip under two unstated weightings of two exact components.
    x = (9, 1)
    y = (5, 5)
    w1 = lambda p: 9 * p[0] + 1 * p[1]
    w2 = lambda p: 1 * p[0] + 9 * p[1]
    rank_flip = (w1(x) > w1(y)) and (w2(x) < w2(y))
    print(f"  X(9,1)/Y(5,5) rank flip {w1(x)}>{w1(y)} vs {w2(x)}<{w2(y)}: {'PASS' if rank_flip else 'FAIL'}")
    ok = ok and rank_flip
    return ok


def main():
    offline = "--offline" in sys.argv[1:]
    ok = offline_check() if offline else live_check()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
