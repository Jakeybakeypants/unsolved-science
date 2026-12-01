import json

spec = {
    "id": "LIFE-20227",
    "title": "Disorders of sexual differentiation in children: a critical look at open questions (part I)",
    "field": "Biomedical Sciences",
    "subfield": "Genetics & Genomic Medicine",
    "publication_year": 2018,
    "cited_by_count": 2,
    "statement": "Peer-reviewed open frontier (2018, 2 citations) in Biomedical Sciences \u203a Genetics & Genomic Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/life-20227",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

print("=== Check 1: statement carries zero problem-specific information ===")
template = ("Peer-reviewed open frontier ({y}, {c} citations) in {f} \u203a {s}. "
            "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.")
rebuilt = template.format(y=spec["publication_year"], c=spec["cited_by_count"],
                          f=spec["field"], s=spec["subfield"])
print("statement == pure template(year, cites, field, subfield):", rebuilt == spec["statement"])
title_tokens = [t.strip(":()").lower() for t in spec["title"].split()]
content = [t for t in title_tokens if len(t) > 4 and t not in ("part", "critical", "about")]
hits = [t for t in content if t in spec["statement"].lower()]
print("title content words:", content)
print("title content words appearing in statement:", hits, "->", len(hits))
assert rebuilt == spec["statement"] and len(hits) == 0

print()
print("=== Check 2: criteria contain no quantitative acceptance condition ===")
crit = spec["verification"]["criteria"]
digits = sum(ch.isdigit() for ch in crit)
quant_words = ["threshold", "auc", "p-value", "error", "dataset", "cohort", "karyotype",
               "gene", "sensitivity", "specificity", "accuracy", "sample", "endpoint", "hypothesis"]
found = [w for w in quant_words if w in crit.lower()]
print("digits in criteria:", digits, "| metric/dataset/endpoint words found:", found)
assert digits == 0 and not found

print()
print("=== Check 3: stage 2 is a disjunction, so the 'lab' tier collapses to opinion ===")
def passes(stage1_reproducible, lab_confirmation, expert_review):
    # literal reading: "... screening followed by experimental lab confirmation OR expert review"
    return stage1_reproducible and (lab_confirmation or expert_review)

cases = {
    "no wet-lab data, reviewer says OK": (True, False, True),
    "wet-lab data, no review": (True, True, False),
    "no wet-lab, no review": (True, False, False),
}
for k, v in cases.items():
    print(f"{k:40s} -> pass={passes(*v)}")
assert passes(True, False, True)

print()
print("=== Check 4: tier / adapter / compute / verifier-repo mismatches ===")
v = spec["verification"]
mismatch = []
if v["tier"] == "tier3_hybrid_lab" and v["compute_runs_on"] == "contributor_local":
    mismatch.append("wet-lab stage cannot run on contributor_local compute")
if "pending" in v["verifier_repo"]:
    mismatch.append("verifier_repo is a 'pending' placeholder, so no code checks stage 1")
if v["adapter"] == "protocol_peer_review" and "reproducible" in crit:
    mismatch.append("'reproducible in-silico screening' is claimed but the adapter is human peer review, with no machine check")
for m in mismatch:
    print(" -", m)
assert len(mismatch) == 3

print()
print("=== Check 5: any payload is equally (in)valid under the spec ===")
def spec_defined_acceptance(payload):
    # The spec defines no input schema, metric or threshold, so the only
    # spec-derived function is a constant. Any payload gets the same verdict.
    return "undetermined (no rubric)"
payloads = [{}, {"claim": "lorem ipsum"}, {"claim": "46,XY DSD prevalence is 1/4500"}, {"x": list(range(5))}]
verdicts = {json.dumps(p): spec_defined_acceptance(p) for p in payloads}
for k, val in verdicts.items():
    print(k, "->", val)
assert len(set(verdicts.values())) == 1

print()
print("RESULT: LIFE-20227 has no concrete testable claim and no machine-checkable criterion. "
      "Its tier3 lab stage is optional under the literal wording, and it is incompatible with "
      "contributor_local compute and a pending verifier. Acceptance is therefore decided "
      "entirely by unconstrained reviewer judgment.")
