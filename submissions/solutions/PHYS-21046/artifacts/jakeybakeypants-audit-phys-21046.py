#!/usr/bin/env python3
"""Spec-audit artifact for PHYS-21046.

Live mode (default): verifies the catalog source identity against Crossref
and OpenAlex for DOI 10.1016/s0262-4079(10)61581-3.

Offline mode (--offline): checks the local catalog entry (tier, criteria,
verifier state, absence of any pinned formal target) and runs labeled
SYNTHETIC exact-arithmetic fixtures showing the criterion admits opposite
verdicts. The fixtures prove nothing about quantum gravity; they only
demonstrate that the acceptance criterion is target-blind and
threshold-ambiguous.

Python 3.12 standard library only.
"""

import json
import re
import sys
import urllib.parse
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.1016/s0262-4079(10)61581-3"
EXPECTED_YEAR = 2010
TITLE_NEEDLE = "quantum gravity"
PROBLEM_ID = "PHYS-21046"

failures = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" -- {detail}" if detail else ""))
    if not ok:
        failures.append(label)
    return ok


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", (text or "").lower()).strip()


def live_check():
    confirmed = 0
    # Crossref
    try:
        url = "https://api.crossref.org/works/" + urllib.parse.quote(DOI, safe="")
        data = fetch_json(url)["message"]
        titles = data.get("title") or []
        title = titles[0] if titles else ""
        year = None
        for key in ("published", "issued", "created"):
            parts = ((data.get(key) or {}).get("date-parts") or [[None]])[0]
            if parts and parts[0]:
                year = parts[0]
                break
        ok_title = TITLE_NEEDLE in norm(title)
        ok_year = year == EXPECTED_YEAR
        check("crossref title mentions quantum gravity", ok_title, title)
        check("crossref year == 2010", ok_year, str(year))
        if ok_title and ok_year:
            confirmed += 1
    except Exception as exc:  # network/rate-limit: skip, do not fail
        print(f"[SKIP] crossref -- {exc}")
    # OpenAlex
    try:
        url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(DOI, safe="")
        data = fetch_json(url)
        title = data.get("display_name") or data.get("title") or ""
        year = data.get("publication_year")
        ok_title = TITLE_NEEDLE in norm(title)
        ok_year = year == EXPECTED_YEAR
        check("openalex title mentions quantum gravity", ok_title, title)
        check("openalex year == 2010", ok_year, str(year))
        if ok_title and ok_year:
            confirmed += 1
    except Exception as exc:
        print(f"[SKIP] openalex -- {exc}")
    check("at least one provider confirms identity", confirmed >= 1, f"{confirmed} provider(s)")


def catalog_entry():
    # Worktree root is three levels up from submissions/solutions/<ID>/artifacts/
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "physical-sciences.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for item in items:
        if item.get("id") == PROBLEM_ID:
            return item
    return None


def offline_check():
    entry = catalog_entry()
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    check("catalog title", entry.get("title") == "The big unsolved problem quantum gravity",
          str(entry.get("title")))
    check("catalog status open", entry.get("status") == "open")
    check("catalog year 2010", entry.get("publication_year") == 2010)
    ver = entry.get("verification") or {}
    check("tier is tier1_formal", ver.get("tier") == "tier1_formal", str(ver.get("tier")))
    check("adapter is exact_numeric_verifier", ver.get("adapter") == "exact_numeric_verifier")
    check("verifier pending", ver.get("verifier_repo") == "verifiers/pending/phys-21046",
          str(ver.get("verifier_repo")))
    criteria = ver.get("criteria") or ""
    check("criteria demand formal proof", "Formal proof" in criteria, criteria)
    check("criteria demand zero approximation", "zero approximation" in criteria)
    text = norm((entry.get("statement") or "") + " " + criteria)
    pinned_terms = [
        "theorem", "lemma", "definition", "dataset", "metric", "accuracy",
        "baseline", "hypothesis", "sample", "threshold", "numeric target",
        "hamiltonian", "action", "amplitude", "loop quantum", "string theory",
        "einstein field", "planck scale", "spin network", "graviton",
    ]
    present = [t for t in pinned_terms if t in text]
    check("no pinned formal target terms in statement+criteria", not present, ", ".join(present))
    pinning_keys = {"theorem", "definition", "dataset", "metric", "numeric_target",
                    "threshold", "tolerance", "target", "quantity"}
    check("verification object has no pinning keys", not (pinning_keys & set(ver.keys())),
          ", ".join(sorted(ver.keys())))
    statement = entry.get("statement") or ""
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement
          and "Ready for anti-loophole formalization" in statement)

    # --- SYNTHETIC fixtures (labeled synthetic; prove no physics claim) ---
    # Fixture 1: same exact score, opposite verdicts under two unstated bars.
    score = Fraction(3, 5)
    weak_bar = Fraction(1, 2)
    strong_bar = Fraction(7, 10)
    check("SYNTHETIC fixture 1: 3/5 passes weak bar 1/2", score > weak_bar)
    check("SYNTHETIC fixture 1: 3/5 fails strong bar 7/10", score < strong_bar)
    control = Fraction(4, 5)
    check("SYNTHETIC fixture 1 control: 4/5 passes both bars",
          control > weak_bar and control > strong_bar)

    # Fixture 2: target-blindness. The literal criterion ("a formal proof
    # exists") accepts an unrelated-lemma proof exactly like an
    # intended-target proof; a no-proof submission fails both readings.
    def literal_criterion(has_proof):
        return bool(has_proof)

    check("SYNTHETIC fixture 2: unrelated-lemma proof passes literal criterion",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture 2: intended-target proof passes identically",
          literal_criterion(True) is True)
    check("SYNTHETIC fixture 2 control: no proof fails",
          literal_criterion(False) is False)

    # Fixture 3: rank flip across two metric weightings.
    x, y = (9, 1), (5, 5)
    w1, w2 = (9, 1), (1, 9)
    dot = lambda a, w: a[0] * w[0] + a[1] * w[1]
    check("SYNTHETIC fixture 3: X beats Y under weighting (9,1)",
          dot(x, w1) == 82 and dot(y, w1) == 50 and dot(x, w1) > dot(y, w1))
    check("SYNTHETIC fixture 3: X loses to Y under weighting (1,9)",
          dot(x, w2) == 18 and dot(y, w2) == 50 and dot(x, w2) < dot(y, w2))


def main():
    if "--offline" in sys.argv:
        offline_check()
    else:
        live_check()
    if failures:
        print(f"OVERALL: FAIL ({len(failures)} failing check(s))")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
