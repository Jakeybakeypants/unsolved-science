#!/usr/bin/env python3.12
"""Spec-audit artifact for PHYS-21481 (Unsolved Science).

Problem: "The Swampland Distance Conjecture for Kahler moduli" (2019),
DOI 10.1007/jhep08(2019)075, catalogued as tier1_formal /
exact_numeric_verifier with verifier verifiers/pending/phys-21481.

This audit concerns the CATALOG ENTRY only. The source paper is a genuine
physics paper about a named conjecture; nothing here claims the paper lacks
a target. The loophole is that the entry demands a formal proof (or exact
numeric verification) while pinning no statement, definitions/conventions,
proof system/encoding, or numeric target, so the literal criteria are
target-blind and yield opposite verdicts under unstated bars.

Modes:
  live (default): catalog checks + Crossref/OpenAlex identity check for the
                  DOI (title + year). Requires >=1 provider to confirm;
                  HTTP 429/404 are treated as SKIP.
  --offline:      catalog checks + labeled SYNTHETIC exact-fraction fixtures
                  demonstrating opposite verdicts under unstated bars.

Python 3.12 standard library only. Prints "OVERALL: PASS" and exits 0 on
success.
"""

import json
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

PROBLEM_ID = "PHYS-21481"
DOI = "10.1007/jhep08(2019)075"
EXPECTED_TITLE = "The Swampland Distance Conjecture for Kahler moduli"
EXPECTED_YEAR = 2019
SHARD_REL = "web/data/shards/physical-sciences.json"

PINNING_TERMS = [
    "theorem", "conjecture statement", "lemma", "definition", "hypothesis",
    "assumption", "model", "dataset", "metric", "bound", "tolerance",
    "inequality", "encoding", "weighting", "threshold", "refutation",
    "conventions", "proof system", "claim",
]
SUBJECT_TERMS = [
    "swampland", "distance conjecture", "kahler", "moduli", "tower",
    "infinite distance",
]

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    status = "PASS" if ok else "FAIL"
    line = f"[{status}] {name}"
    if detail:
        line += f" -- {detail}"
    print(line)
    return bool(ok)


def repo_root():
    here = Path(__file__).resolve()
    # .../submissions/solutions/PHYS-21481/artifacts/<this file>
    for cand in [here.parents[4], Path.cwd()]:
        if (cand / SHARD_REL).exists():
            return cand
    return here.parents[4]


def load_record():
    shard = repo_root() / SHARD_REL
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def catalog_checks():
    rec = load_record()
    if not check("catalog record present", rec is not None, PROBLEM_ID):
        return
    check("catalog id matches", rec.get("id") == PROBLEM_ID)
    check("catalog title matches (normalized)",
          titles_match(rec.get("title", ""), EXPECTED_TITLE), rec.get("title", ""))
    check("catalog year matches", rec.get("publication_year") == EXPECTED_YEAR,
          str(rec.get("publication_year")))
    check("catalog status open", rec.get("status") == "open")
    check("entry flags spec_audit needed", rec.get("spec_audit") == "community_audit_needed")
    src_url = (rec.get("sources") or [{}])[0].get("url", "")
    check("catalog source is the DOI", src_url == f"https://doi.org/{DOI}", src_url)

    ver = rec.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier",
          ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier is pending", ver.get("verifier_repo") == "verifiers/pending/phys-21481",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria", "")
    check("criteria demand formal proof / exact verification",
          "Formal proof (Lean 4 / Coq)" in criteria and "exact algebraic/numeric verification" in criteria)
    expected_keys = {"adapter", "compute_runs_on", "criteria", "tier", "verifier_repo"}
    check("verification object has zero pinning keys",
          set(ver.keys()) == expected_keys, f"keys={sorted(ver.keys())}")

    statement = rec.get("statement", "")
    check("statement is boilerplate",
          statement.startswith("Peer-reviewed open frontier"), statement[:60])

    blob = (statement + " " + criteria).lower()
    present = [t for t in PINNING_TERMS if t in blob]
    check("statement+criteria name no pinning term", present == [], f"present={present}")
    present_subj = [t for t in SUBJECT_TERMS if t in blob]
    check("statement+criteria name no subject term", present_subj == [],
          f"present={present_subj}")


def normalize_title(t):
    t = unicodedata.normalize("NFKD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.lower()
    t = "".join(c if c.isalnum() else " " for c in t)
    return " ".join(t.split())


def titles_match(a, b):
    na, nb = normalize_title(a), normalize_title(b)
    return bool(na) and (na == nb or na in nb or nb in na)


def year_ok(years):
    return any(isinstance(y, int) and abs(y - EXPECTED_YEAR) <= 1 for y in years)


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = skipped = failed = 0

    # Crossref
    try:
        url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
        msg = fetch_json(url).get("message", {})
        titles = msg.get("title") or []
        years = []
        for key in ("published", "published-print", "published-online", "issued", "created"):
            dp = (msg.get(key) or {}).get("date-parts") or []
            if dp and dp[0] and isinstance(dp[0][0], int):
                years.append(dp[0][0])
        ok = bool(titles) and titles_match(titles[0], EXPECTED_TITLE) and year_ok(years)
        if ok:
            confirmed += 1
            check("Crossref confirms DOI title+year", True, f"years={years}")
        else:
            failed += 1
            check("Crossref confirms DOI title+year", False,
                  f"title={titles[:1]} years={years}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] Crossref HTTP {e.code} for {DOI}")
        else:
            failed += 1
            check("Crossref confirms DOI title+year", False, f"HTTP {e.code}")
    except Exception as e:  # network errors etc. -> SKIP, never silently pass
        skipped += 1
        print(f"[SKIP] Crossref error: {e}")

    # OpenAlex
    try:
        url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(DOI, safe="/()")
        work = fetch_json(url)
        title = work.get("display_name") or work.get("title") or ""
        year = work.get("publication_year")
        ok = titles_match(title, EXPECTED_TITLE) and year_ok([year])
        if ok:
            confirmed += 1
            check("OpenAlex confirms DOI title+year", True,
                  f"{work.get('id', '')} year={year}")
        else:
            failed += 1
            check("OpenAlex confirms DOI title+year", False, f"title={title!r} year={year}")
    except urllib.error.HTTPError as e:
        if e.code in (429, 404):
            skipped += 1
            print(f"[SKIP] OpenAlex HTTP {e.code} for {DOI}")
        else:
            failed += 1
            check("OpenAlex confirms DOI title+year", False, f"HTTP {e.code}")
    except Exception as e:
        skipped += 1
        print(f"[SKIP] OpenAlex error: {e}")

    print(f"providers: confirmed={confirmed} skipped={skipped} failed={failed}")
    check("at least one provider confirms", confirmed >= 1)
    check("no provider contradicts", failed == 0)


def offline_fixtures():
    print("SYNTHETIC FIXTURES (labeled synthetic; exact fractions; not data about the paper):")

    # Opposite verdicts for the same score under two unstated bars.
    score = Fraction(3, 5)
    check("SYNTHETIC score 3/5 passes unstated bar 1/2", score >= Fraction(1, 2))
    check("SYNTHETIC score 3/5 fails unstated bar 7/10", score < Fraction(7, 10))
    # Controls: a high score passes both bars; zero fails both.
    check("SYNTHETIC control 4/5 passes both bars",
          Fraction(4, 5) >= Fraction(7, 10) >= Fraction(1, 2))
    check("SYNTHETIC control 0 fails both bars", Fraction(0) < Fraction(1, 2))

    # Target-blindness: the literal tier1 criterion ("a formal proof exists")
    # cannot distinguish a proof of the intended statement from a proof of an
    # unrelated lemma, because the entry pins no target statement.
    def literal_tier1(proof_exists):
        return bool(proof_exists)

    check("SYNTHETIC intended-target proof passes literal criterion",
          literal_tier1(True) is True)
    check("SYNTHETIC unrelated-lemma proof passes literal criterion identically",
          literal_tier1(True) == literal_tier1(True))
    check("SYNTHETIC no-proof control fails literal criterion",
          literal_tier1(False) is False)

    # Rank flip under two unstated component weightings.
    x = (Fraction(9, 10), Fraction(1, 10))
    y = (Fraction(1, 2), Fraction(1, 2))

    def weighted(v, w):
        return (w[0] * v[0] + w[1] * v[1]) / (w[0] + w[1])

    xw1, yw1 = weighted(x, (9, 1)), weighted(y, (9, 1))
    xw2, yw2 = weighted(x, (1, 9)), weighted(y, (1, 9))
    check("SYNTHETIC rank flip: X>Y under weighting (9,1)", xw1 > yw1,
          f"X={xw1} Y={yw1}")
    check("SYNTHETIC rank flip: X<Y under weighting (1,9)", xw2 < yw2,
          f"X={xw2} Y={yw2}")


def main(argv):
    offline = "--offline" in argv
    catalog_checks()
    if offline:
        offline_fixtures()
    else:
        live_checks()
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    if passed == total and total > 0:
        print(f"OVERALL: PASS ({passed}/{total} checks)")
        return 0
    print(f"OVERALL: FAIL ({passed}/{total} checks)")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
