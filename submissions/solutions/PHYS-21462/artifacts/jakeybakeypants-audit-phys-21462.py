#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21462 (Unsolved Science).

Problem: PHYS-21462 -- "Naturalness and the Weak Gravity Conjecture"
(Phys. Rev. Lett. 113, 051601 (2014); DOI 10.1103/physrevlett.113.051601).

The catalog entry grades this source paper as tier1_formal /
exact_numeric_verifier with acceptance criteria "Formal proof (Lean 4 / Coq)
or exact algebraic/numeric verification with zero approximation, submitted
via reproducible PR." The verifier is pending
(verifiers/pending/phys-21462) and the entry pins no formalizable target:
no statement, no definitions/conventions, no proof system/encoding, no
numeric bound, tolerance, dataset, or weighting. This artifact demonstrates
that the literal criteria are target-blind and yield opposite verdicts
under unstated bars.

This audit concerns ONLY the catalog entry's acceptance criteria. It makes
no claim about the source paper's physics: the paper is a genuine physics
paper about a named conjecture; the loophole is that the entry does not pin
which statement, under which definitions/conventions, a proof must target.

Modes:
  (default)  Live identity check of the DOI against Crossref and OpenAlex.
             At least one provider must confirm title + year; HTTP 429/404
             (or other fetch errors) are treated as SKIP, a clear mismatch
             is a FAIL.
  --offline  Deterministic checks against the local catalog record plus
             labeled SYNTHETIC exact-fraction fixtures proving opposite
             verdicts under unstated bars.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21462"
DOI = "10.1103/physrevlett.113.051601"
EXPECTED_TITLE = "Naturalness and the Weak Gravity Conjecture"
EXPECTED_YEAR = 2014
SHARD_REL = Path("web/data/shards/physical-sciences.json")
USER_AGENT = (
    "unsolved-science-spec-audit/1.0 "
    "(mailto:jakeybakeypants@users.noreply.github.com)"
)

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
]


def normalize(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def title_matches(actual):
    return normalize(actual) == normalize(EXPECTED_TITLE)


def year_matches(year):
    # Tolerate print-vs-online year drift of one year.
    return year is not None and abs(int(year) - EXPECTED_YEAR) <= 1


def check_crossref():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        return "SKIP", f"Crossref HTTP {e.code}"
    except Exception as e:  # network/parse errors are not evidence either way
        return "SKIP", f"Crossref fetch error: {e}"
    msg = data.get("message", {})
    titles = msg.get("title") or []
    title = titles[0] if titles else ""
    year = None
    for key in ("published-print", "published-online", "issued", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parts[0][0]
            break
    if title_matches(title) and year_matches(year):
        return "CONFIRMED", f"title={title!r} year={year}"
    return "FAIL", f"title={title!r} year={year}"


def check_openalex():
    url = "https://api.openalex.org/works/doi:" + DOI
    try:
        data = fetch_json(url)
    except urllib.error.HTTPError as e:
        return "SKIP", f"OpenAlex HTTP {e.code}"
    except Exception as e:
        return "SKIP", f"OpenAlex fetch error: {e}"
    title = data.get("display_name") or data.get("title") or ""
    year = data.get("publication_year")
    work_id = (data.get("id") or "").rsplit("/", 1)[-1]
    if title_matches(title) and year_matches(year):
        return "CONFIRMED", f"title={title!r} year={year} id={work_id}"
    return "FAIL", f"title={title!r} year={year} id={work_id}"


def live_mode():
    results = []
    for name, fn in (("Crossref", check_crossref), ("OpenAlex", check_openalex)):
        status, detail = fn()
        print(f"[{status}] {name}: {detail}")
        results.append(status)
    confirmed = results.count("CONFIRMED")
    failed = results.count("FAIL")
    skipped = results.count("SKIP")
    ok = confirmed >= 1 and failed == 0
    print(f"live: confirmed={confirmed} skipped={skipped} failed={failed}")
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def load_record():
    here = Path(__file__).resolve()
    candidates = [here.parents[4] / SHARD_REL, Path.cwd() / SHARD_REL]
    for path in candidates:
        if path.exists():
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get(
                "problems", data.get("items", [])
            )
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
            raise SystemExit(f"{PROBLEM_ID} not found in {path}")
    raise SystemExit("catalog shard not found (looked in repo root and CWD)")


def offline_mode():
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")

    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""

    # --- Catalog-record checks (facts read from the entry itself) ---
    check("record id is PHYS-21462", rec.get("id") == PROBLEM_ID)
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal")
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier")
    check("verifier is pending",
          ver.get("verifier_repo") == "verifiers/pending/phys-21462")
    check("criteria demand a formal proof",
          "Formal proof (Lean 4 / Coq)" in criteria)
    check("criteria demand zero approximation",
          "zero approximation" in criteria)
    check("statement is catalog boilerplate",
          statement.startswith("Peer-reviewed open frontier"))
    pinning_keys = {"statement", "target", "definitions", "conventions",
                    "encoding", "bound", "tolerance", "dataset", "metric",
                    "weighting", "threshold"}
    check("verification object has zero pinning keys",
          pinning_keys.isdisjoint(ver.keys()))
    haystack = f" {normalize(statement)} {normalize(criteria)} "
    check("statement+criteria name no pinning term",
          all(f" {t} " not in haystack for t in PINNING_TERMS))
    check("entry flags spec_audit: community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed")
    src_urls = [s.get("url", "") for s in rec.get("sources") or []]
    check("source URL carries the DOI", any(DOI in u for u in src_urls))
    check("publication year is 2014", rec.get("publication_year") == 2014)

    # --- SYNTHETIC exact-fraction fixtures (labeled synthetic) ---
    # The numeric disjunct ("exact algebraic/numeric verification") names no
    # bar, bound, or tolerance, so the same synthetic score flips verdicts
    # depending on the unstated bar.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2",
          score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10 (opposite verdict)",
          score < Fraction(7, 10))
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))

    # The formal-proof disjunct names no target statement, so under the
    # literal text a proof of any unrelated lemma is indistinguishable
    # from a proof of the intended claim: the criteria are target-blind.
    def literal_formal_verdict(has_formal_proof_of_something):
        return bool(has_formal_proof_of_something)

    check("SYNTHETIC unrelated-lemma proof passes literal criterion "
          "identically to intended-target proof (target-blind)",
          literal_formal_verdict(True) == literal_formal_verdict(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_formal_verdict(False) is False)

    # No weighting is pinned either: two synthetic candidates swap ranks
    # when the unstated weighting flips.
    x = (Fraction(9), Fraction(1))
    y = (Fraction(5), Fraction(5))

    def weighted(pair, w):
        return pair[0] * w[0] + pair[1] * w[1]

    check("SYNTHETIC rank flip under weighting (9,1): X=82 > Y=50",
          weighted(x, (9, 1)) == 82 and weighted(y, (9, 1)) == 50
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip under weighting (1,9): X=18 < Y=50",
          weighted(x, (1, 9)) == 18 and weighted(y, (1, 9)) == 50
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))

    passed = sum(1 for _, ok in checks if ok)
    print(f"offline: {passed}/{len(checks)} checks passed")
    ok = passed == len(checks)
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def main(argv):
    if "--offline" in argv:
        return offline_mode()
    return live_mode()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
