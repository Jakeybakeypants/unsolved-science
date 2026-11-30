#!/usr/bin/env python3.12
"""Spec-audit artifact for FORM-21693 (stdlib only).

Live mode: verifies bibliographic identity of DOI 10.20935/al1999 via
Crossref + OpenAlex (title/year agreement; 429 treated as SKIP, at
least one provider must confirm).

Offline mode (--offline): exact checks against the catalog entry plus
labeled SYNTHETIC fixtures proving the acceptance criteria admit
opposite verdicts and are target-blind. No Collatz claim is made; the
variant fixture only shows that an unpinned variant changes truth
values of a reachability claim.
"""
import json
import re
import sys
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.20935/al1999"
EXPECTED_TITLE = ("Autonomous Version of Collatz Conjecture: Freedom of "
                  "Choice Makes Unsolved Problem Solvable")
EXPECTED_YEAR = 2021
PROBLEM_ID = "FORM-21693"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" ({detail})" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "muse-unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        d = fetch_json("https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe=""))
        m = d["message"]
        title = (m.get("title") or [""])[0]
        year = m.get("issued", {}).get("date-parts", [[None]])[0][0]
        check("crossref title match", title == EXPECTED_TITLE, title[:60])
        check("crossref year match", year == EXPECTED_YEAR, str(year))
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
    except Exception as e:
        print(f"SKIP: crossref ({repr(e)[:80]})")
    # OpenAlex
    try:
        d = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        check("openalex title match", d.get("title") == EXPECTED_TITLE, str(d.get("title"))[:60])
        check("openalex year match", d.get("publication_year") == EXPECTED_YEAR,
              str(d.get("publication_year")))
        if d.get("title") == EXPECTED_TITLE and d.get("publication_year") == EXPECTED_YEAR:
            confirmed += 1
    except Exception as e:
        print(f"SKIP: openalex ({repr(e)[:80]})")
    check("at least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def find_catalog_entry():
    # Worktree root is three levels up from artifacts/ dir's problem folder.
    here = Path(__file__).resolve()
    for parent in here.parents:
        shard = parent / "web" / "data" / "shards" / "formal-sciences.json"
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline_checks():
    entry = find_catalog_entry()
    check("catalog entry found", entry is not None)
    if entry is None:
        return
    check("catalog title match", entry.get("title") == EXPECTED_TITLE)
    check("catalog year match", entry.get("publication_year") == EXPECTED_YEAR)
    check("status open", entry.get("status") == "open")
    v = entry.get("verification") or {}
    check("tier1_formal", v.get("tier") == "tier1_formal", str(v.get("tier")))
    check("exact_numeric_verifier", v.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", v.get("verifier_repo") == "verifiers/pending/form-21693",
          str(v.get("verifier_repo")))
    criteria = v.get("criteria", "")
    check("criteria demand formal proof", "Formal proof" in criteria)
    # No pinning keys in the verification object.
    pin_keys = {"theorem", "statement", "definition", "bound", "variant",
                "target", "dataset", "metric", "numeric_target", "quantifier"}
    check("verification object has no pinning keys", not (pin_keys & set(v.keys())),
          str(sorted(v.keys())))
    text = (entry.get("statement", "") + " " + criteria).lower()
    check("boilerplate statement", "peer-reviewed open frontier" in text)
    # The catalog pins no Collatz variant/statement/bound.
    pinned_terms = ["3n+1", "3n + 1", "n/2", "positive integer", "for all",
                    "theorem", "lemma", "definition", "bound", "variant",
                    "collatz map", "hailstone", "reaches 1"]
    found = [t for t in pinned_terms if t in text]
    check("statement+criteria pin no Collatz variant/bound/target", not found,
          f"found={found}")

    # --- SYNTHETIC fixture 1: opposite verdicts under unstated bars ---
    score = Fraction(3, 5)
    weak, strong = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC fixture1: 3/5 passes weak bar 1/2", score > weak)
    check("SYNTHETIC fixture1: 3/5 fails strong bar 7/10", not (score > strong))
    check("SYNTHETIC fixture1: control 4/5 passes both",
          Fraction(4, 5) > weak and Fraction(4, 5) > strong)

    # --- SYNTHETIC fixture 2: target-blindness of the literal criterion ---
    def literal_criterion(proof_present):
        # "Formal proof ... submitted via reproducible PR" — no target named.
        return bool(proof_present)
    check("SYNTHETIC fixture2: unrelated-lemma proof passes literal criterion",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture2: intended-target proof passes identically",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture2: no-proof control fails", literal_criterion(False) is False)

    # --- SYNTHETIC fixture 3: unpinned variant flips a reachability claim ---
    def reaches_one(start, odd_rule, max_steps=1000):
        n, seen = start, set()
        for _ in range(max_steps):
            if n == 1:
                return True
            if n in seen:
                return False  # cycle not containing 1
            seen.add(n)
            n = n // 2 if n % 2 == 0 else odd_rule(n)
        return False
    standard = reaches_one(3, lambda n: 3 * n + 1)   # 3,10,5,16,8,4,2,1
    variant = reaches_one(3, lambda n: 3 * n + 3)    # 3,12,6,3,... cycle
    check("SYNTHETIC fixture3: standard map reaches 1 from 3", standard is True)
    check("SYNTHETIC fixture3: variant map cycles, never reaches 1", variant is False)
    check("SYNTHETIC fixture3: claim truth depends on unpinned variant",
          standard != variant)

    # --- SYNTHETIC fixture 4: metric weighting rank flip ---
    X, Y = (9, 1), (5, 5)
    w1 = (9, 1)
    w2 = (1, 9)
    s = lambda p, w: p[0] * w[0] + p[1] * w[1]
    check("SYNTHETIC fixture4: W1 ranks X>Y (82>50)", s(X, w1) == 82 and s(Y, w1) == 50)
    check("SYNTHETIC fixture4: W2 ranks X<Y (18<50)", s(X, w2) == 18 and s(Y, w2) == 50)


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    failed = [r for r in RESULTS if not r[1]]
    print(f"OVERALL: {'PASS' if not failed else 'FAIL'} "
          f"({len(RESULTS) - len(failed)}/{len(RESULTS)} checks)")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
