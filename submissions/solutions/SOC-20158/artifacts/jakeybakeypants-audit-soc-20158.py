#!/usr/bin/env python3
"""Spec-audit artifact for SOC-20158 (Unsolved Science).

"E Pluribus Unum: Impact Entrepreneurship as a Solution to Grand Challenges"
(2019, DOI 10.5465/amp.2019.0130) is catalogued as tier3_hybrid_lab /
protocol_peer_review, requiring "reproducible in-silico / analytical
screening followed by experimental lab confirmation or expert review", with
verifier verifiers/pending/soc-20158 and a boilerplate statement that names
no hypothesis, population, intervention, metric, dataset, or protocol.

Live mode: verifies the source identity against Crossref and OpenAlex.
Offline mode (--offline): exact checks on the catalog entry plus labeled
SYNTHETIC fixtures showing the criterion admits opposite verdicts for the
same submission under two compliant readings.

Python 3.12 standard library only. Deterministic.
"""

import json
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.5465/amp.2019.0130"
EXPECTED_TITLE = "E Pluribus Unum: Impact Entrepreneurship as a Solution to Grand Challenges"
EXPECTED_YEAR = 2019
PROBLEM_ID = "SOC-20158"
SHARD = "web/data/shards/social-sciences.json"

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}" + (f" -- {detail}" if detail else ""))
    return ok


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "unsolved-science-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def norm_title(t):
    return " ".join(t.lower().split())


def live():
    ok = True
    # Crossref
    try:
        data = fetch_json(f"https://api.crossref.org/works/{DOI}")
        msg = data.get("message", {})
        title = (msg.get("title") or [""])[0]
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        ok &= check("Crossref title matches catalog", norm_title(title) == norm_title(EXPECTED_TITLE), title)
        ok &= check("Crossref year matches catalog", year == EXPECTED_YEAR, str(year))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: Crossref rate-limited (429)")
        else:
            ok &= check("Crossref fetch", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        ok &= check("Crossref fetch", False, repr(e))
    # OpenAlex
    try:
        data = fetch_json(f"https://api.openalex.org/works/doi:{DOI}")
        title = data.get("title") or data.get("display_name") or ""
        year = data.get("publication_year")
        ok &= check("OpenAlex title matches catalog", norm_title(title) == norm_title(EXPECTED_TITLE), title)
        ok &= check("OpenAlex year matches catalog", year == EXPECTED_YEAR, str(year))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP: OpenAlex rate-limited (429)")
        else:
            ok &= check("OpenAlex fetch", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        ok &= check("OpenAlex fetch", False, repr(e))
    return ok


def load_entry():
    root = Path(__file__).resolve()
    # artifacts -> SOC-20158 -> solutions -> submissions -> repo root
    for parent in root.parents:
        shard = parent / SHARD
        if shard.exists():
            data = json.loads(shard.read_text())
            items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
            for it in items:
                if it.get("id") == PROBLEM_ID:
                    return it
    return None


def offline():
    ok = True
    entry = load_entry()
    ok &= check("Catalog entry found", entry is not None)
    if entry is None:
        return ok
    ver = entry.get("verification") or {}
    ok &= check("Title matches", entry.get("title") == EXPECTED_TITLE, entry.get("title", ""))
    ok &= check("Status open", entry.get("status") == "open")
    ok &= check("Tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    ok &= check("Adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review", str(ver.get("adapter")))
    ok &= check("Verifier pending", ver.get("verifier_repo") == "verifiers/pending/soc-20158", str(ver.get("verifier_repo")))
    criteria = ver.get("criteria", "")
    ok &= check("Criteria require lab confirmation", "experimental lab confirmation" in criteria)
    ok &= check("Criteria contain 'or expert review' disjunction", "or expert review" in criteria)

    statement = entry.get("statement", "")
    text = (statement + " " + criteria).lower()
    # Word-boundary matching: naive substrings false-positive on boilerplate
    # ("firm" inside "confirmation", "entrepreneur" inside the field name
    # "Entrepreneurship & Innovation"), which name no pinned task.
    import re
    pinned = ["hypothesis", "population", "intervention", "metric", "dataset",
              "protocol", "threshold", "sample size", "effect size", "p-value"]
    present = [p for p in pinned if re.search(r"\b" + re.escape(p) + r"\b", text)]
    ok &= check("No pinned task terms in statement+criteria", not present, f"found: {present}")
    ok &= check("Statement is boilerplate (no paper-specific content)",
                "Peer-reviewed open frontier" in statement and "Ready for anti-loophole formalization" in statement)

    # SYNTHETIC fixture (labeled synthetic; exact Fraction arithmetic).
    # A hypothetical submission scores 3/5 on an unstated screening scale.
    # Reading A (lenient bar 1/2, expert review suffices): PASS.
    # Reading B (strict bar 7/10, lab confirmation required): FAIL.
    # The catalog names no bar and no single confirmation route, so both
    # readings comply with the written criterion.
    score = Fraction(3, 5)
    lenient_bar, strict_bar = Fraction(1, 2), Fraction(7, 10)
    ok &= check("SYNTHETIC: score 3/5 passes lenient bar 1/2", score > lenient_bar)
    ok &= check("SYNTHETIC: same score 3/5 fails strict bar 7/10", score < strict_bar)
    control = Fraction(4, 5)
    ok &= check("SYNTHETIC: control 4/5 passes both bars", control > strict_bar and control > lenient_bar)

    # SYNTHETIC disjunction fixture: an expert-approved submission with no
    # lab work passes the "or expert review" branch and fails the
    # lab-required branch of the same sentence.
    expert_approved, lab_confirmed = True, False
    or_reading = expert_approved or lab_confirmed
    lab_reading = lab_confirmed
    ok &= check("SYNTHETIC: expert-only passes OR-reading", or_reading)
    ok &= check("SYNTHETIC: expert-only fails lab-required reading", not lab_reading)
    return ok


def main():
    mode = "--offline" if "--offline" in sys.argv else "live"
    print(f"Mode: {mode}")
    ok = offline() if mode == "--offline" else live()
    print(f"OVERALL: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
