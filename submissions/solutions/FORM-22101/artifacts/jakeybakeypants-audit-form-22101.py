#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-22101 (Unsolved Science).

Catalog entry FORM-22101 is graded tier1_formal / exact_numeric_verifier
with criteria demanding a formal proof (Lean 4 / Coq) or exact numeric
verification with zero approximation, but the entry pins no statement,
definitions/conventions, proof system/encoding, or numeric target, and its
verifier is unimplemented (verifiers/pending/form-22101).

This artifact demonstrates that, from the catalog record itself:
  * live mode    - verifies the source paper's identity (DOI
                   10.1016/j.cnsns.2013.07.026) via Crossref and OpenAlex
                   (title + year; >=1 provider must confirm; HTTP 429/404
                   count as SKIP), and runs the catalog checks.
  * --offline    - runs the catalog checks plus labeled SYNTHETIC
                   exact-fraction fixtures showing the literal criteria
                   are target-blind and give opposite verdicts under
                   unstated bars.

The synthetic fixtures model the entry's acceptance criteria only; they
make no claim about the source paper's mathematics. The paper is a
genuine mathematics paper about a named conjecture; this audit concerns
the catalog entry, which does not pin which statement a proof must target.

Python 3.12 standard library only. Exit 0 and print "OVERALL: PASS" on
success.
"""

import json
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "FORM-22101"
DOI = "10.1016/j.cnsns.2013.07.026"
EXPECTED_TITLE = (
    "Numerical justification of Leonov conjecture on Lyapunov dimension "
    "of Rossler attractor"
)
EXPECTED_YEAR = 2013

PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "statement", "conventions", "proof system", "quantifier", "claim",
]
SUBJECT_TERMS = ["leonov", "lyapunov", "rossler", "rössler", "attractor",
                 "dimension"]
KNOWN_VERIFICATION_KEYS = {
    "adapter", "compute_runs_on", "criteria", "tier", "verifier_repo",
}

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" :: {detail}"
    print(line)
    return ok


def find_shard():
    """Locate web/data/shards/formal-sciences.json from the artifact path
    or the current working directory."""
    rel = Path("web/data/shards/formal-sciences.json")
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        cand = parent / rel
        if cand.is_file():
            return cand
    cand = Path.cwd() / rel
    if cand.is_file():
        return cand
    return None


def load_record():
    shard = find_shard()
    if shard is None:
        return None
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get(
        "problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record FORM-22101 found", rec is not None):
        return
    v = rec.get("verification") or {}
    check("tier is tier1_formal", v.get("tier") == "tier1_formal",
          f"tier={v.get('tier')!r}")
    check("adapter is exact_numeric_verifier",
          v.get("adapter") == "exact_numeric_verifier",
          f"adapter={v.get('adapter')!r}")
    check("verifier is pending/unimplemented",
          v.get("verifier_repo") == "verifiers/pending/form-22101",
          f"verifier_repo={v.get('verifier_repo')!r}")
    pin_keys = sorted(set(v.keys()) - KNOWN_VERIFICATION_KEYS)
    check("verification object has zero pinning keys", pin_keys == [],
          f"keys={sorted(v.keys())} pinning={pin_keys}")
    stmt = rec.get("statement") or ""
    check("statement is boilerplate frontier text",
          "Peer-reviewed open frontier" in stmt
          and "Ready for anti-loophole formalization" in stmt,
          f"statement={stmt[:80]!r}...")
    text = (stmt + " " + (v.get("criteria") or "")).lower()
    present_pin = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning term", present_pin == [],
          f"present={present_pin}")
    present_subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")
    check("entry flags community_audit_needed",
          rec.get("spec_audit") == "community_audit_needed",
          f"spec_audit={rec.get('spec_audit')!r}")


def normalize_title(title):
    t = unicodedata.normalize("NFKD", title or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9]+", " ", t.lower())
    return re.sub(r"\s+", " ", t).strip()


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "unsolved-science-spec-audit/1.0",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def provider_verdict(name, title, years):
    """Return 'CONFIRMED', 'SKIP', or 'FAILED' for one provider."""
    title_ok = normalize_title(title) == normalize_title(EXPECTED_TITLE)
    year_ok = EXPECTED_YEAR in years
    year_note = ""
    if not year_ok and years and min(abs(y - EXPECTED_YEAR) for y in years) == 1:
        # Print-vs-online year off-by-one is a known indexing artifact.
        year_ok = True
        year_note = " (year off by one: print vs online, tolerated)"
    if title_ok and year_ok:
        print(f"[{name}] CONFIRMED title match, years={years}{year_note}")
        return "CONFIRMED"
    print(f"[{name}] FAILED title_ok={title_ok} years={years} title={title!r}")
    return "FAILED"


def live_checks():
    verdicts = []
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        years = []
        for key in ("published-print", "published-online", "issued",
                    "created", "indexed"):
            parts = ((msg.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                years.append(parts[0])
        verdicts.append(provider_verdict("Crossref", title, years))
    except urllib.error.HTTPError as e:
        print(f"[Crossref] SKIP (HTTP {e.code})")
        verdicts.append("SKIP")
    except Exception as e:  # network etc.
        print(f"[Crossref] SKIP ({type(e).__name__}: {e})")
        verdicts.append("SKIP")
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        years = [data["publication_year"]] if data.get("publication_year") else []
        verdicts.append(provider_verdict("OpenAlex", title, years))
    except urllib.error.HTTPError as e:
        print(f"[OpenAlex] SKIP (HTTP {e.code})")
        verdicts.append("SKIP")
    except Exception as e:
        print(f"[OpenAlex] SKIP ({type(e).__name__}: {e})")
        verdicts.append("SKIP")

    confirmed = verdicts.count("CONFIRMED")
    skipped = verdicts.count("SKIP")
    failed = verdicts.count("FAILED")
    print(f"confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms source identity", confirmed >= 1,
          f"confirmed={confirmed}")
    check("no provider contradicts source identity", failed == 0,
          f"failed={failed}")


def synthetic_checks():
    """Labeled SYNTHETIC exact-fraction fixtures. These model the entry's
    acceptance criteria (an unstated numeric bar / unstated weighting /
    unpinned proof target), not the source paper's mathematics."""
    print("SYNTHETIC fixtures (exact fractions; model the criteria only):")
    # Opposite verdicts under unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2),
          f"{score} >= 1/2")
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10),
          f"{score} < 7/10")
    # Controls.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # Target-blindness: the literal criterion 'a formal proof exists'
    # cannot distinguish an unrelated lemma from the intended target,
    # because the entry pins no target statement.
    def literal_criterion_accepts(proof_target):
        return proof_target is not None  # any proof satisfies the text

    check("SYNTHETIC unrelated-lemma proof passes literal criterion",
          literal_criterion_accepts("unrelated lemma"))
    check("SYNTHETIC intended-target proof passes identically (target-blind)",
          literal_criterion_accepts("intended target")
          == literal_criterion_accepts("unrelated lemma"))
    check("SYNTHETIC no-proof control fails literal criterion",
          not literal_criterion_accepts(None))
    # Rank flip under unstated weightings.
    def weighted(pair, weights):
        (a, b), (wa, wb) = pair, weights
        return (wa * a + wb * b) / (wa + wb)

    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))
    check("SYNTHETIC rank: weights (9,1) give X=41/50 > Y=1/2",
          weighted(x, (9, 1)) == Fraction(41, 50)
          and weighted(y, (9, 1)) == Fraction(1, 2)
          and weighted(x, (9, 1)) > weighted(y, (9, 1)))
    check("SYNTHETIC rank flip: weights (1,9) give X=9/50 < Y=1/2",
          weighted(x, (1, 9)) == Fraction(9, 50)
          and weighted(y, (1, 9)) == Fraction(1, 2)
          and weighted(x, (1, 9)) < weighted(y, (1, 9)))


def main(argv):
    offline = "--offline" in argv
    catalog_checks()
    if offline:
        synthetic_checks()
    else:
        live_checks()
    total = len(results)
    passed = sum(1 for _, ok in results if ok)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
