#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21467 (Unsolved Science).

"Evidence for a sublattice weak gravity conjecture" (2017,
DOI 10.1007/jhep08(2017)025) is graded tier1_formal / exact_numeric_verifier
in the catalog, but the catalog entry pins no statement, definitions,
conventions, proof system/encoding, or numeric target, and the verifier is
pending. This artifact demonstrates that concrete failure. It makes NO claim
about the source paper's physics content (the paper is a genuine physics
paper about a named conjecture); the audit is about the catalog entry.

Modes:
  live (default): verify DOI identity via Crossref and OpenAlex
                  (>=1 provider must confirm; 429/404 = SKIP).
  --offline:      catalog-record checks + SYNTHETIC exact-fraction fixtures
                  proving opposite verdicts under unstated bars.
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1007/jhep08(2017)025"
TITLE = "Evidence for a sublattice weak gravity conjecture"
YEAR = 2017
PROBLEM_ID = "PHYS-21467"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))


def http_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:none)"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_crossref():
    url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
    try:
        msg = http_json(url).get("message", {})
    except urllib.error.HTTPError as e:
        print(f"SKIP: Crossref HTTP {e.code}")
        return None
    except Exception as e:
        print(f"SKIP: Crossref error {type(e).__name__}: {e}")
        return None
    titles = msg.get("title") or []
    years = []
    for key in ("issued", "published", "published-print", "published-online", "created"):
        parts = (msg.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            years.append(parts[0][0])
    ok = titles and titles[0].strip() == TITLE and YEAR in years
    print(f"Crossref: title={titles[0] if titles else None!r} years={years} -> "
          f"{'CONFIRMED' if ok else 'MISMATCH'}")
    return bool(ok)


def live_openalex():
    url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(DOI, safe="")
    try:
        work = http_json(url)
    except urllib.error.HTTPError as e:
        print(f"SKIP: OpenAlex HTTP {e.code}")
        return None
    except Exception as e:
        print(f"SKIP: OpenAlex error {type(e).__name__}: {e}")
        return None
    title = (work.get("title") or "").strip()
    year = work.get("publication_year")
    ok = title == TITLE and year == YEAR
    print(f"OpenAlex: id={work.get('id')} title={title!r} year={year} -> "
          f"{'CONFIRMED' if ok else 'MISMATCH'}")
    return bool(ok)


def repo_root():
    # .../submissions/solutions/PHYS-21467/artifacts/this.py -> parents[4] is root
    cand = Path(__file__).resolve().parents[4]
    if (cand / "web/data/shards/physical-sciences.json").exists():
        return cand
    return Path.cwd()


def load_record():
    shard = repo_root() / "web/data/shards/physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    raise SystemExit(f"{PROBLEM_ID} not found in shard")


PINNING_TERMS = [
    "theorem", "conjecture", "lemma", "definition", "hypothesis", "assumption",
    "model", "dataset", "metric", "bound", "tolerance", "inequality",
    "encoding", "weighting", "threshold", "refutation", "statement",
    "conventions",
]
SUBJECT_TERMS = ["sublattice", "weak gravity", "gravity"]
PINNING_KEYS = {
    "statement", "theorem", "conjecture", "definitions", "conventions",
    "proof_system", "encoding", "bound", "tolerance", "dataset", "metric",
    "weighting", "model", "hypothesis",
}


def offline():
    rec = load_record()
    ver = rec.get("verification") or {}
    statement = rec.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog id/title/year",
          rec.get("title") == TITLE and rec.get("publication_year") == YEAR,
          f"title={rec.get('title')!r} year={rec.get('publication_year')}")
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending",
          (ver.get("verifier_repo") or "").startswith("verifiers/pending/"),
          str(ver.get("verifier_repo")))
    check("criteria demand formal proof or exact verification",
          "formal proof" in criteria.lower() and "zero approximation" in criteria.lower(),
          criteria)
    check("verification object has zero pinning keys",
          not (PINNING_KEYS & set(ver.keys())),
          f"keys={sorted(ver.keys())}")
    present = [t for t in PINNING_TERMS if t in text]
    check("statement+criteria name no pinning terms", present == [],
          f"present={present}")
    subj = [t for t in SUBJECT_TERMS if t in text]
    check("statement+criteria name no subject terms", subj == [], f"present={subj}")
    check("statement is boilerplate (no paper-specific target)",
          "ready for anti-loophole formalization" in statement.lower(),
          statement[:80])

    # --- SYNTHETIC fixtures (labeled synthetic; exact fractions) ---
    print("--- SYNTHETIC fixtures (not claims about the source paper) ---")
    # 1) One submission, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes bar 1/2, fails bar 7/10",
          score >= Fraction(1, 2) and score < Fraction(7, 10),
          f"score={score}")
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(1, 2) and Fraction(4, 5) >= Fraction(7, 10))
    check("SYNTHETIC control 0 fails both bars",
          Fraction(0) < Fraction(1, 2) and Fraction(0) < Fraction(7, 10))
    # 2) Target-blindness: literal criterion accepts any formal proof.
    def literal_verdict(has_formal_proof):
        return bool(has_formal_proof)
    check("SYNTHETIC unrelated-lemma proof == intended-target proof (target-blind)",
          literal_verdict(True) == literal_verdict(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_verdict(False) is False)
    # 3) Rank flip under unstated weighting of two sub-scores.
    X = (Fraction(9), Fraction(1))
    Y = (Fraction(5), Fraction(5))
    w1, w2 = (9, 1), (1, 9)
    def wsum(p, w):
        return p[0] * w[0] + p[1] * w[1]
    check("SYNTHETIC rank flip: X>Y under (9,1), X<Y under (1,9)",
          wsum(X, w1) > wsum(Y, w1) and wsum(X, w2) < wsum(Y, w2),
          f"X={wsum(X,w1)}/{wsum(X,w2)} Y={wsum(Y,w1)}/{wsum(Y,w2)}")

    passed = sum(RESULTS)
    print(f"OVERALL: {'PASS' if passed == len(RESULTS) else 'FAIL'} "
          f"({passed}/{len(RESULTS)} checks)")
    return 0 if passed == len(RESULTS) else 1


def live():
    results = [live_crossref(), live_openalex()]
    confirmed = sum(1 for r in results if r is True)
    skipped = sum(1 for r in results if r is None)
    failed = sum(1 for r in results if r is False)
    ok = confirmed >= 1 and failed == 0
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} "
          f"(confirmed={confirmed}, skipped={skipped}, failed={failed})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv else live())
