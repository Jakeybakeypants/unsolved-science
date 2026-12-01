import json
import itertools

SPEC = json.loads('''{
 "id": "SOC-20367",
 "title": "Maneuvering responsive, tactical, and preventive innovation in an innovation ecosystem to address the grand challenge of organized crime",
 "domain": "Social Sciences",
 "field": "Business & Management",
 "subfield": "Entrepreneurship & Innovation",
 "statement": "Peer-reviewed open frontier (2023, 12 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
 "verification": {
  "tier": "tier3_hybrid_lab",
  "adapter": "protocol_peer_review",
  "verifier_repo": "verifiers/pending/soc-20367",
  "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
  "compute_runs_on": "contributor_local"
 }
}''')

STOP = {"in", "an", "to", "the", "of", "and", "a", "on", "for", "or", "is", "in"}


def toks(s):
    out = []
    cur = []
    for ch in s.lower():
        if ch.isalnum():
            cur.append(ch)
        else:
            if cur:
                out.append("".join(cur))
            cur = []
    if cur:
        out.append("".join(cur))
    return [t for t in out if t not in STOP]


print("=== CHECK 1: statement carries no problem content ===")
title_terms = set(toks(SPEC["title"]))
stmt_terms = set(toks(SPEC["statement"]))
overlap = sorted(title_terms & stmt_terms)
missing = sorted(title_terms - stmt_terms)
print("title content terms:", len(title_terms))
print("present in statement:", overlap, "(only via the subfield label)")
print("missing from statement:", missing)
print("coverage = %.2f" % (len(overlap) / len(title_terms)))
for t in ("organized", "crime", "tactical", "preventive", "responsive", "ecosystem"):
    assert t not in stmt_terms
# Any mention of a target, variable, quantity, dataset, or success threshold?
quant_words = {"threshold", "error", "rate", "accuracy", "p", "n", "sample", "dataset", "metric", "effect", "baseline"}
crit_terms = set(toks(SPEC["verification"]["criteria"]))
has_digit = any(c.isdigit() for c in SPEC["verification"]["criteria"])
print("criteria mention any metric/threshold word:", sorted(crit_terms & quant_words))
print("criteria contain any number:", has_digit)
assert not (crit_terms & quant_words) and not has_digit

print()
print("=== CHECK 2: tier / adapter / domain mismatch ===")
v = SPEC["verification"]
lab_terms = [w for w in ("lab", "experimental", "in-silico") if w in v["criteria"].lower()]
print("domain:", SPEC["domain"], "| field:", SPEC["field"])
print("tier:", v["tier"], "| adapter:", v["adapter"])
print("lab/in-silico terms demanded by criteria:", lab_terms)
print("verifier_repo is a 'pending' placeholder:", "pending" in v["verifier_repo"])
assert "pending" in v["verifier_repo"]
assert v["tier"].endswith("lab") and SPEC["domain"] == "Social Sciences"

print()
print("=== CHECK 3: acceptance predicate is underdetermined ===")
# Criteria: 'in-silico / analytical screening followed by experimental lab confirmation or expert review'
stage1 = ["none", "analytic"]
stage2 = ["none", "lab", "expert"]
readings = {
    "R1 sequential: S1 AND (lab OR expert)": lambda s1, s2: s1 == "analytic" and s2 in ("lab", "expert"),
    "R2 flat OR: S1 OR lab OR expert": lambda s1, s2: s1 == "analytic" or s2 in ("lab", "expert"),
    "R3 lab mandatory: S1 AND lab": lambda s1, s2: s1 == "analytic" and s2 == "lab",
}
combos = list(itertools.product(stage1, stage2))
accept = {}
for name, f in readings.items():
    accept[name] = {c for c in combos if f(*c)}
    print("%-42s accepts %d/%d evidence combos" % (name, len(accept[name]), len(combos)))
trivial = ("none", "expert")  # no analysis, one unqualified expert opinion
for name in readings:
    print("  trivial submission (no analysis, 1 expert opinion) under", name.split(":")[0], "->", trivial in accept[name])
assert trivial in accept["R2 flat OR: S1 OR lab OR expert"]
assert trivial not in accept["R1 sequential: S1 AND (lab OR expert)"]
sets = [frozenset(s) for s in accept.values()]
print("distinct accepted-sets across plausible readings:", len(set(sets)))
assert len(set(sets)) == 3

print()
print("=== CHECK 4: 'expert review' has zero constraints ===")
review_fields_specified = [k for k in v if k in ("reviewer_qualification", "rubric", "min_reviewers", "conflict_policy")]
print("reviewer/rubric/quorum fields in verification block:", review_fields_specified)
assert review_fields_specified == []
# With no quorum or rubric, a self-selected reviewer count of 1 suffices; a strict 2/3 quorum would reject.
print("Self-endorsement passes an unspecified quorum: True (min_reviewers undefined)")

print()
print("VERDICT: SOC-20367 has no formal problem, no metric/threshold, a lab tier for a")
print("management-science topic, a pending verifier, and an ambiguous 'or' acceptance rule")
print("that a trivial non-quantitative submission passes under one reading.")
