#!/usr/bin/env python3.12
"""Spec-audit artifact for HUM-20076 (Unsolved Science).

HUM-20076 — "Introduction: Open Questions, Opaque Transmissions" (2017,
DOI 10.3366/para.2017.0233), a literary-theory introduction published in
*Paragraph*.

The catalog grades it tier3_hybrid_lab / protocol_peer_review with criteria
"Two-stage validation: reproducible in-silico / analytical screening followed
by experimental lab confirmation or expert review." and verifier
verifiers/pending/hum-20076. This artifact demonstrates the concrete failure:
the boilerplate statement + criteria name no hypothesis, metric, dataset,
assay, protocol, or threshold, and the "lab confirmation OR expert review"
disjunction admits opposite verdicts for the same submission. All fixtures
below are SYNTHETIC (labeled as such); they prove a property of the criteria
text, not any literary claim.

Modes:
  python3.12 jakeybakeypants-audit-hum-20076.py            # live Crossref/OpenAlex check + offline checks
  python3.12 jakeybakeypants-audit-hum-20076.py --offline  # offline exact test only

Exit code 0 and "OVERALL: PASS" on success.
"""
import json
import sys
import urllib.request
from fractions import Fraction

DOI = "10.3366/para.2017.0233"
EXPECTED_TITLE = "Introduction: Open Questions, Opaque Transmissions"
EXPECTED_YEAR = 2017

CATALOG = {
    "id": "HUM-20076",
    "title": "Introduction: Open Questions, Opaque Transmissions",
    "domain": "Arts & Humanities",
    "field": "Literature",
    "subfield": "Literary Theory & Criticism",
    "status": "open",
    "publication_year": 2017,
    "statement": (
        "Peer-reviewed open frontier (2017, 3 citations) in Literature "
        "\u203a Literary Theory & Criticism. Ready for anti-loophole "
        "formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/hum-20076",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical "
            "screening followed by experimental lab confirmation or "
            "expert review."
        ),
    },
    "sources": [{"url": "https://doi.org/10.3366/para.2017.0233"}],
}

FAILURES = []


def check(label, ok, detail=""):
    status = "PASS" if ok else "FAIL"
    print(f"[{status}] {label}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAILURES.append(label)


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "unsolved-audit/1.0 (mailto:jakeybakeypants@users.noreply.github.com)"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def live_check():
    print("== Live source check (Crossref + OpenAlex) ==")
    confirmed = 0

    try:
        d = fetch_json(f"https://api.crossref.org/works/{DOI}")
        m = d.get("message", {})
        titles = m.get("title") or []
        year = (m.get("issued", {}).get("date-parts", [[None]])[0][0])
        ok = bool(titles) and titles[0] == EXPECTED_TITLE and year == EXPECTED_YEAR
        check("Crossref title/year match", ok, f"{titles!r} year={year}")
        if ok:
            confirmed += 1
    except Exception as e:  # noqa: BLE001 - report, do not crash
        print(f"[SKIP] Crossref lookup failed: {e}")

    try:
        d = fetch_json(f"https://api.openalex.org/works/https://doi.org/{DOI}")
        ok = d.get("title") == EXPECTED_TITLE and d.get("publication_year") == EXPECTED_YEAR
        check("OpenAlex title/year match", ok, f"{d.get('title')!r} year={d.get('publication_year')}")
        if ok:
            confirmed += 1
    except Exception as e:  # noqa: BLE001
        print(f"[SKIP] OpenAlex lookup failed: {e}")

    check("At least one provider confirms identity", confirmed >= 1, f"confirmed={confirmed}")


def offline_check():
    print("== Offline exact test (catalog text + synthetic fixtures) ==")
    v = CATALOG["verification"]

    check("Catalog title matches expected", CATALOG["title"] == EXPECTED_TITLE)
    check("Title is an 'Introduction' (humanities intro marker)", CATALOG["title"].startswith("Introduction"))
    check("Status open", CATALOG["status"] == "open")
    check("Year 2017", CATALOG["publication_year"] == 2017)
    check("Tier is tier3_hybrid_lab", v["tier"] == "tier3_hybrid_lab")
    check("Adapter is protocol_peer_review", v["adapter"] == "protocol_peer_review")
    check("Verifier pending", v["verifier_repo"] == "verifiers/pending/hum-20076")
    check("Criteria require lab confirmation", "experimental lab confirmation" in v["criteria"])
    check("Criteria contain 'or expert review' disjunction", "or expert review" in v["criteria"])
    check("Criteria mention in-silico screening stage", "in-silico" in v["criteria"])

    text = (CATALOG["statement"] + " " + v["criteria"]).lower()
    pinned_terms = [
        "hypothesis", "metric", "dataset", "protocol", "threshold", "assay",
        "population", "sample size", "effect size", "p-value", "organism",
        "species", "text", "corpus", "manuscript", "edition", "author",
        "transmission", "philology", "reading",
    ]
    found = [t for t in pinned_terms if t in text]
    check("No pinned-task terms in statement+criteria", not found, f"found={found}")

    pinning_keys = {"hypothesis", "metric", "dataset", "protocol", "threshold",
                    "baseline", "seed", "assay", "population"}
    present_keys = pinning_keys & set(v.keys())
    check("No pinning keys in verification object", not present_keys, f"present={present_keys}")

    check(
        "Statement is boilerplate ('Peer-reviewed open frontier')",
        CATALOG["statement"].startswith("Peer-reviewed open frontier"),
    )
    check(
        "Source URL is the DOI",
        CATALOG["sources"][0]["url"] == f"https://doi.org/{DOI}",
    )

    # ---- SYNTHETIC fixtures (labeled synthetic; exact Fraction arithmetic) ----
    # Fixture 1: same study scores pass lenient bars, fail strict bars.
    screening = Fraction(7, 10)
    lab = Fraction(3, 5)
    lenient = (Fraction(1, 2), Fraction(1, 2))
    strict = (Fraction(4, 5), Fraction(3, 4))
    passes_lenient = screening > lenient[0] and lab > lenient[1]
    passes_strict = screening > strict[0] and lab > strict[1]
    check(
        "SYNTHETIC fixture 1: same scores pass lenient bars, fail strict bars (opposite verdicts)",
        passes_lenient and not passes_strict,
        f"screening={screening} lab={lab}",
    )

    zero = Fraction(0, 1)
    zero_fails = not (zero > lenient[0] and zero > lenient[1]) and not (zero > strict[0] and zero > strict[1])
    check("SYNTHETIC fixture 1 control: zero scores fail under both bar sets", zero_fails)

    # Fixture 2: expert-only submission passes the OR-reading, fails the lab-required reading.
    has_lab = False
    has_expert_review = True
    or_reading = has_lab or has_expert_review
    lab_reading = has_lab
    check(
        "SYNTHETIC fixture 2: expert-only submission passes OR-reading, fails lab-required reading",
        or_reading and not lab_reading,
    )


def main():
    offline_only = "--offline" in sys.argv[1:]
    if not offline_only:
        live_check()
    offline_check()
    if FAILURES:
        print(f"OVERALL: FAIL ({len(FAILURES)} failing checks)")
        return 1
    print("OVERALL: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
