#!/usr/bin/env python3.12
"""Spec-audit artifact for HUM-20036.

Verifies (a) live bibliographic identity of the cataloged source via
Crossref + OpenAlex, and (b) offline, exactly, that the catalog entry
grades a religious-philosophy journal article as a tier3_hybrid_lab
"lab confirmation" benchmark while naming no hypothesis, metric,
dataset, or protocol, with a pending verifier -- so the same
submission receives opposite verdicts under two compliant readings
of the stated criteria.

Synthetic fixtures are labeled SYNTHETIC and prove only the criteria
ambiguity; they make no claim about Russian religious philosophy.
Python 3.12 standard library only.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from fractions import Fraction
from pathlib import Path

DOI = "10.18384/2310-7227-2019-1-108-117"
EXPECTED_TITLE = "ONTOLOGICAL INTEGRITY AS AN UNSOLVED PROBLEM OF RUSSIAN RELIGIOUS PHILOSOPHY"
EXPECTED_YEAR = 2019
PROBLEM_ID = "HUM-20036"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def fetch_json(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "muse-unsolved-science/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def live_checks():
    confirmed = 0
    # Crossref
    try:
        msg = fetch_json(f"https://api.crossref.org/works/{DOI}").get("message", {})
        title = (msg.get("title") or [""])[0].strip().upper()
        year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
        check("crossref title matches catalog", title == EXPECTED_TITLE, title)
        check("crossref year == 2019", year == EXPECTED_YEAR, str(year))
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP  crossref rate-limited (429)")
        else:
            check("crossref reachable", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("crossref reachable", False, str(e))
    # OpenAlex
    try:
        work = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        title = (work.get("title") or "").strip().upper()
        year = work.get("publication_year")
        check("openalex title matches catalog", title == EXPECTED_TITLE, title)
        check("openalex year == 2019", year == EXPECTED_YEAR, str(year))
        if title == EXPECTED_TITLE and year == EXPECTED_YEAR:
            confirmed += 1
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("SKIP  openalex rate-limited (429)")
        else:
            check("openalex reachable", False, f"HTTP {e.code}")
    except Exception as e:  # noqa: BLE001
        check("openalex reachable", False, str(e))
    check("at least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def catalog_entry():
    root = Path(__file__).resolve().parents[4]
    shard = root / "web" / "data" / "shards" / "arts-humanities.json"
    data = json.loads(shard.read_text())
    items = data if isinstance(data, list) else data.get("problems", data.get("items", []))
    for it in items:
        if it.get("id") == PROBLEM_ID:
            return it
    return None


def offline_checks():
    entry = catalog_entry()
    check("catalog entry exists", entry is not None)
    if entry is None:
        return
    ver = entry.get("verification") or {}
    statement = entry.get("statement") or ""
    criteria = ver.get("criteria") or ""
    text = (statement + " " + criteria).lower()

    check("catalog title matches", (entry.get("title") or "").upper() == EXPECTED_TITLE)
    check("catalog year == 2019", entry.get("publication_year") == EXPECTED_YEAR)
    check("status open", entry.get("status") == "open")
    check("tier is tier3_hybrid_lab", ver.get("tier") == "tier3_hybrid_lab", str(ver.get("tier")))
    check("adapter is protocol_peer_review", ver.get("adapter") == "protocol_peer_review")
    check("criteria require lab confirmation", "lab confirmation" in criteria.lower())
    check("criteria contain 'or expert review' disjunction", "or expert review" in criteria.lower())
    check(
        "verifier pending",
        ver.get("verifier_repo") == "verifiers/pending/hum-20036",
        str(ver.get("verifier_repo")),
    )
    check("statement is boilerplate", "Peer-reviewed open frontier" in statement)

    # No pinned task terms anywhere in statement + criteria.
    # (Field labels in the boilerplate, e.g. "Philosophy > Philosophy
    # of Science", are not task-pinning terms and are excluded.)
    pinned = [
        "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
        "population", "sample size", "effect size", "p-value", "corpus",
        "manuscript", "textual", "russian", "religious",
        "ontological", "integrity",
    ]
    present = [t for t in pinned if re.search(r"\b" + re.escape(t) + r"\b", text)]
    check("no pinned task terms in statement+criteria", present == [], f"present={present}")

    # No pinning keys in the verification object.
    pin_keys = {"hypothesis", "metric", "dataset", "protocol", "threshold",
                "assay", "population", "corpus", "baseline", "seed"}
    extra = pin_keys & set(ver.keys())
    check("no pinning keys in verification object", extra == set(), f"extra={extra}")

    # SYNTHETIC fixture 1: same two-stage scores, opposite verdicts
    # under lenient vs strict unstated bars.
    screening, lab = Fraction(7, 10), Fraction(3, 5)
    lenient = screening > Fraction(1, 2) and lab > Fraction(1, 2)
    strict = screening > Fraction(4, 5) and lab > Fraction(3, 4)
    check("SYNTHETIC fixture1 lenient bars pass", lenient is True)
    check("SYNTHETIC fixture1 strict bars fail", strict is False)
    zero_lenient = Fraction(0) > Fraction(1, 2)
    check("SYNTHETIC fixture1 zero control fails", zero_lenient is False)

    # SYNTHETIC fixture 2: expert-only submission passes the
    # "or expert review" reading, fails the lab-required reading.
    expert_only = {"lab_confirmation": False, "expert_review": True}
    or_reading = expert_only["lab_confirmation"] or expert_only["expert_review"]
    lab_reading = expert_only["lab_confirmation"] and expert_only["expert_review"]
    check("SYNTHETIC fixture2 OR-reading passes", or_reading is True)
    check("SYNTHETIC fixture2 lab-required reading fails", lab_reading is False)


def main():
    if "--offline" in sys.argv:
        offline_checks()
    else:
        live_checks()
        offline_checks()
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    print("OVERALL:", "PASS" if not failed else "FAIL")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
