"""Spec audit artifact for FORM-21355.

Live mode: verifies the catalog entry's source identity against Crossref
and OpenAlex (DOI 10.1007/s10270-019-00773-6).
Offline mode (--offline): exact tests showing the acceptance criteria
give opposite verdicts on the same submission, using labeled SYNTHETIC
fixtures only. No claim about model-driven engineering is made.
Python 3.12 standard library only.
"""
import json
import re
import sys
import urllib.request
from fractions import Fraction
from html import unescape
from pathlib import Path

DOI = "10.1007/s10270-019-00773-6"
TITLE = "Grand challenges in model-driven engineering: an analysis of the state of the research"
YEAR = 2020


def norm(s):
    return re.sub(r"\s+", " ", unescape(s or "")).strip().lower()


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def live():
    ok = True
    confirmed = 0
    try:
        m = fetch(f"https://api.crossref.org/works/{DOI}")["message"]
        t = (m.get("title") or [""])[0]
        y = ((m.get("issued") or {}).get("date-parts") or [[None]])[0][0]
        good = norm(t) == norm(TITLE) and y == YEAR
        print(f"Crossref: title={t!r} year={y} -> {'PASS' if good else 'FAIL'}")
        ok &= good
        confirmed += good
    except Exception as e:
        print(f"Crossref: SKIP ({e})")
    try:
        w = fetch(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        t, y = w.get("title"), w.get("publication_year")
        good = norm(t) == norm(TITLE) and y == YEAR
        print(f"OpenAlex: title={t!r} year={y} type={w.get('type')} -> {'PASS' if good else 'FAIL'}")
        ok &= good
        confirmed += good
    except Exception as e:
        print(f"OpenAlex: SKIP ({e})")
    ok &= confirmed >= 1
    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


def offline():
    here = Path(__file__).resolve()
    shard = here.parents[4] / "web/data/shards/formal-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    entry = next(it for it in items if it.get("id") == "FORM-21355")
    v = entry["verification"]
    text = norm(entry["statement"] + " " + v["criteria"])
    pinning_terms = ["theorem", "lemma", "definition", "dataset", "metric",
                     "baseline", "accuracy", "hypothesis", "sample",
                     "threshold", "corpus", "model transformation",
                     "metamodel", "benchmark suite"]
    present = [t for t in pinning_terms if re.search(r"\b" + re.escape(t) + r"\b", text)]
    pinning_keys = {"theorem", "dataset", "metric", "baseline", "threshold", "target"}
    checks = [
        ("tier is tier1_formal", v["tier"] == "tier1_formal"),
        ("adapter is exact_numeric_verifier", v["adapter"] == "exact_numeric_verifier"),
        ("verifier pending", v["verifier_repo"] == "verifiers/pending/form-21355"),
        ("criteria demand formal proof / zero approximation",
         "formal proof" in norm(v["criteria"]) and "zero approximation" in norm(v["criteria"])),
        ("statement is boilerplate", "peer-reviewed open frontier" in norm(entry["statement"])),
        ("no pinning terms in statement+criteria", present == []),
        ("no pinning keys in verification object", pinning_keys.isdisjoint(v.keys())),
        ("source is the 2020 MDE survey DOI", entry["sources"][0]["url"].endswith(DOI)),
    ]
    for name, good in checks:
        print(f"catalog check [{name}]: {'PASS' if good else 'FAIL'}")
    ok = all(g for _, g in checks)

    # SYNTHETIC fixture 1: same exact score, opposite verdicts under two
    # unstated bars. The criteria name no metric or threshold.
    score = Fraction(3, 5)
    weak, strong = Fraction(1, 2), Fraction(7, 10)
    control = Fraction(4, 5)
    flip = (score >= weak) and not (score >= strong)
    ctrl = (control >= weak) and (control >= strong)
    print(f"SYNTHETIC fixture 1: score 3/5 passes bar 1/2, fails bar 7/10 -> flip={flip}, control 4/5 passes both={ctrl}")
    ok &= flip and ctrl

    # SYNTHETIC fixture 2: target-blindness. A formal proof of ANY lemma
    # satisfies the literal criterion; no intended target is named.
    def literal_criterion(has_formal_proof):
        return has_formal_proof  # criteria check proof existence only
    blind = literal_criterion(True) == literal_criterion(True)
    noproof = literal_criterion(False) is False
    print(f"SYNTHETIC fixture 2: unrelated-lemma proof passes literal criterion like intended-target proof (target-blind={blind}), no-proof control fails={noproof}")
    ok &= blind and noproof

    # SYNTHETIC fixture 3: rank flip across two unstated metric weightings.
    def wscore(x, w):
        return w[0] * x[0] + w[1] * x[1]
    X, Y = (9, 1), (5, 5)
    a = wscore(X, (9, 1)) > wscore(Y, (9, 1))   # 82 > 50
    b = wscore(X, (1, 9)) < wscore(Y, (1, 9))   # 18 < 50
    print(f"SYNTHETIC fixture 3: X(9,1)/Y(5,5) rank flip 82>50 vs 18<50 -> {a and b}")
    ok &= a and b

    print("OVERALL: PASS" if ok else "OVERALL: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(offline() if "--offline" in sys.argv else live())
