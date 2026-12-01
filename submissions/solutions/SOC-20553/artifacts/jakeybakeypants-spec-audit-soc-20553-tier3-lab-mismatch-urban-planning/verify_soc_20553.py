import json

spec = {
    "id": "SOC-20553",
    "title": "Diritto alla città e responsabilità disciplinari: ambiti di azione e questioni irrisolteThe Right to the City and Planning Responsibilities: perspectives and Unsolved Problems.",
    "domain": "Social Sciences",
    "field": "Geography",
    "subfield": "Urban Studies & Planning",
    "publication_year": 2012,
    "cited_by_count": 0,
    "statement": "Peer-reviewed open frontier (2012, 0 citations) in Geography › Urban Studies & Planning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20553",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
    },
}

print("== SOC-20553 specification audit ==")

# 1. Title: two language versions fused with no delimiter
t = spec["title"]
i = t.find("irrisolteThe")
print("[1] fused-title index:", i)
assert i > 0
it_part = t[: i + len("irrisolte")]
en_part = t[i + len("irrisolte"):]
print("    IT part:", it_part)
print("    EN part:", en_part)
print("    Same string has two non-equivalent parses (IT/EN) and no delimiter; a string-keyed"
      " dedup/lookup on either title will miss this record.")
assert it_part != en_part and not t[i + len("irrisolte") - 1:].startswith("e ")

# 2. Statement carries no problem content: it is a template with 4 slots
template = ("Peer-reviewed open frontier ({year}, {cites} citations) in {field} \u203a {sub}. "
            "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
rebuilt = template.format(year=spec["publication_year"], cites=spec["cited_by_count"],
                          field=spec["field"], sub=spec["subfield"])
print("[2] statement == 4-slot template(year, citations, field, subfield):", rebuilt == spec["statement"])
assert rebuilt == spec["statement"]
# Identical template for an unrelated problem (e.g. a chemistry paper) differs only in the slots
other = template.format(year=2019, cites=7, field="Organic Chemistry", sub="Catalysis")
slot_words = {"2012", "2019", "0", "7"}
print("    Problem-specific information content = slots only; no question, object, variable, or"
      " acceptance condition is stated.")
print("    Question marks / 'whether' / 'prove' / 'show' in statement:",
      sum(spec["statement"].lower().count(w) for w in ["?", "whether", "prove", "show", "determine"]))
assert sum(spec["statement"].lower().count(w) for w in ["?", "whether", "prove", "show", "determine"]) == 0

# 3. Criteria: no numeric threshold, no observable, no pass/fail predicate
c = spec["verification"]["criteria"]
digits = sum(ch.isdigit() for ch in c)
print("[3] digits in criteria:", digits, "(no tolerance / threshold / metric)")
assert digits == 0
quant_terms = ["threshold", "tolerance", "error", "p<", "p <", "accuracy", "metric", "score", "rubric", "%"]
print("    quantitative/rubric terms present:", [q for q in quant_terms if q in c])
assert not any(q in c for q in quant_terms)

# 4. Tier / domain mismatch: stage 2 demands 'experimental lab confirmation'
# for a normative urban-planning / right-to-the-city question
lab_words = ["lab", "in-silico", "experimental"]
hits = [w for w in lab_words if w in c.lower()]
print("[4] domain:", spec["domain"], "/ tier:", spec["verification"]["tier"], "/ lab terms in criteria:", hits)
assert spec["domain"] == "Social Sciences" and len(hits) == 3
print("    No wet-lab / in-silico observable exists for 'planning responsibilities'; stage 1 and 2 are vacuous.")

# 5. Verifier is pending and adapter is discretionary human review
v = spec["verification"]
print("[5] verifier_repo:", v["verifier_repo"], "| adapter:", v["adapter"])
assert "pending" in v["verifier_repo"] and v["adapter"] == "protocol_peer_review"
print("    'or expert review' is an OR-escape: stage 2 can be satisfied by an unspecified reviewer.")

# 6. Demonstrate non-identifiability of acceptance: a spec-derived predicate is a constant
# function of the payload because the criteria define no payload-dependent test.
def spec_derived_verdict(payload):
    # The only tokens the criteria constrain are generic words; nothing is a function of the payload.
    return None  # undefined: no predicate can be derived

payloads = [
    {},
    {"claim": "The city should be planned for its inhabitants."},
    {"claim": "x" * 10000},
    {"claim": "Rigorous, case-studied analysis of Italian municipal planning law."},
]
verdicts = {json.dumps(spec_derived_verdict(p)) for p in payloads}
print("[6] distinct spec-derived verdicts over 4 very different payloads:", len(verdicts), "->", verdicts)
assert len(verdicts) == 1
print("    Empty payload and substantive payload are indistinguishable under the spec.")

print("\nRESULT: spec is a 4-slot template with a fused bilingual title, an inapplicable lab tier,"
      " a pending verifier and zero quantitative criteria -> acceptance is not specified.")
