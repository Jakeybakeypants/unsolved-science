#!/usr/bin/env python3.12
"""Spec audit artifact for FORM-21351: "AI Grand Challenges for Education"
(2013, DOI 10.1609/aimag.v34i4.2490).

Live mode: verifies bibliographic identity via Crossref + OpenAlex.
Offline mode (--offline): checks the catalog entry grades this
grand-challenges paper as a tier1 formal-proof target while pinning no
theorem/definition/dataset/metric, and demonstrates with labeled
SYNTHETIC exact fixtures that the criterion admits opposite verdicts.

Python 3.12 standard library only. No AI-in-education claim is made;
the synthetic fixtures prove only that the acceptance criterion, as
written, is under-determined.
"""
import json
import sys
import urllib.request
import urllib.error
from fractions import Fraction
from pathlib import Path

DOI = "10.1609/aimag.v34i4.2490"
EXPECTED_TITLE = "AI Grand Challenges for Education"
EXPECTED_YEAR = 2013
PROBLEM_ID = "FORM-21351"

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:audit@example.org)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live():
    confirmed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}")["message"]
        titles = msg.get("title") or [""]
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok = titles[0].strip().lower() == EXPECTED_TITLE.lower() and year == EXPECTED_YEAR
        check("Crossref title+year match", ok, f"{titles[0]!r} year={year}")
        confirmed += bool(ok)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: Crossref rate-limited (429)")
        else:
            check("Crossref fetch", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("Crossref fetch", False, str(e))
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        ok = (work.get("title") or "").strip().lower() == EXPECTED_TITLE.lower() and work.get("publication_year") == EXPECTED_YEAR
        check("OpenAlex title+year match", ok, f"{work.get('title')!r} year={work.get('publication_year')} id={work.get('id')}")
        confirmed += bool(ok)
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: OpenAlex rate-limited (429)")
        else:
            check("OpenAlex fetch", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("OpenAlex fetch", False, str(e))
    check("at least one live provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def offline():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "formal-sciences.json"
    data = json.loads(shard.read_text(encoding="utf-8"))
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next((it for it in items if it.get("id") == PROBLEM_ID), None)
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    check("title matches", entry.get("title") == EXPECTED_TITLE, repr(entry.get("title")))
    check("status open", entry.get("status") == "open")
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier", str(ver.get("adapter")))
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/form-21351", str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    statement = entry.get("statement") or ""
    check("criteria demand formal proof", "Formal proof" in criteria)
    check("statement is boilerplate frontier text", "Peer-reviewed open frontier" in statement)
    text = (statement + " " + criteria).lower()
    pinning_terms = ["theorem", "lemma", "definition", "dataset", "metric", "accuracy",
                     "baseline", "hypothesis", "threshold", "numeric target",
                     "student", "tutor", "curriculum", "classroom", "learning gain"]
    present = [t for t in pinning_terms if t in text]
    check("no pinned theorem/dataset/metric terms in statement+criteria", not present, f"present={present}")
    check("verification object has no pinning keys",
          not any(k in ver for k in ("theorem", "dataset", "metric", "target", "baseline", "threshold")))

    # SYNTHETIC fixture 1 (labeled synthetic): same exact score, opposite
    # verdicts under two bars the criterion never states.
    score = Fraction(3, 5)
    weak, strong = Fraction(1, 2), Fraction(7, 10)
    check("SYNTHETIC score 3/5 passes weak bar 1/2", score > weak)
    check("SYNTHETIC score 3/5 fails strong bar 7/10", score < strong)
    control = Fraction(4, 5)
    check("SYNTHETIC control 4/5 passes both bars", control > weak and control > strong)

    # SYNTHETIC fixture 2 (labeled synthetic): target-blindness. The literal
    # criterion accepts any formal proof; an unrelated-lemma proof passes
    # exactly like an intended-target proof, while no proof fails.
    def literal_criterion(has_proof):
        return bool(has_proof)

    check("SYNTHETIC unrelated-lemma proof passes literal criterion", literal_criterion(True))
    check("SYNTHETIC intended-target proof passes identically (target-blind)", literal_criterion(True))
    check("SYNTHETIC no-proof control fails", not literal_criterion(False))

    # SYNTHETIC fixture 3 (labeled synthetic): metric rank-flip.
    def weighted(vec, w):
        return sum(a * b for a, b in zip(vec, w))

    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    check("SYNTHETIC rank-flip W1: X=82 > Y=50", weighted(x, w1) == 82 and weighted(y, w1) == 50)
    check("SYNTHETIC rank-flip W2: X=18 < Y=50", weighted(x, w2) == 18 and weighted(y, w2) == 50)


def main():
    if "--offline" in sys.argv:
        offline()
    else:
        live()
    overall = all(results) and bool(results)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'}")
    return 0 if overall else 1


if __name__ == "__main__":
    sys.exit(main())
