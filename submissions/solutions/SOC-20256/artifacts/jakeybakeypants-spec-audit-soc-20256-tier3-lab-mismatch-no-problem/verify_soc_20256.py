import json
import random

SPEC = {
    "id": "SOC-20256",
    "title": "Identifying Grand Challenges Facing Social Work in the Next Decade: Maximizing Social Policy Engagement",
    "domain": "Social Sciences",
    "subfield": "Public Administration & Policy",
    "statement": "Peer-reviewed open frontier (2016, 39 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20256",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

v = SPEC["verification"]
crit = v["criteria"].lower()
stmt = SPEC["statement"].lower()

print("=== CHECK 1: tier/domain mismatch ===")
lab_tier = "lab" in v["tier"]
lab_text = "experimental lab" in crit
no_lab_domains = {"Social Sciences", "Mathematics", "Computer Science"}
mismatch = lab_tier and lab_text and SPEC["domain"] in no_lab_domains
print("tier requires lab:", lab_tier, "| criteria mention lab:", lab_text, "| domain:", SPEC["domain"])
print("lab/domain mismatch:", mismatch)

print("=== CHECK 2: 'or' collapses stage 2 to unstructured expert review ===")
stage2_has_or = "lab confirmation or expert review" in crit
print("stage 2 is a disjunction:", stage2_has_or)

print("=== CHECK 3: no measurable acceptance content ===")
measurable_markers = ["threshold", "metric", "tolerance", "at least", "at most", "error",
                      "p <", ">=", "<=", "rubric", "score", "kappa", "schema", "payload"]
found = [m for m in measurable_markers if m in crit]
print("measurable markers in criteria:", found, "count =", len(found))
digits_in_crit = sum(ch.isdigit() for ch in crit)
print("digits in criteria:", digits_in_crit)

print("=== CHECK 4: statement is a generic template, not the paper's problem ===")
title_terms = ["grand challenge", "social work", "policy engagement"]
covered = [t for t in title_terms if t in stmt]
print("title concepts present in statement:", covered)
print("template phrase present:", "ready for anti-loophole formalization" in stmt)
print("verifier_repo is placeholder:", "pending" in v["verifier_repo"])

print("=== CHECK 5: stage-1 'screening' is undefined; consistent implementations disagree ===")
def stage1_nonempty(sub):
    return len(sub.get("text", "")) > 0

def stage1_has_quant_table(sub):
    return len(sub.get("table", [])) >= 3

def stage1_cites_source(sub):
    return "10.1080/15588742.2015.1013238" in sub.get("text", "")

vacuous = {"text": "Social work should engage with policy more."}
rigorous = {"text": "Analysis of 10.1080/15588742.2015.1013238", "table": [1, 2, 3]}
impls = [stage1_nonempty, stage1_has_quant_table, stage1_cites_source]
for sub_name, sub in (("vacuous", vacuous), ("rigorous", rigorous)):
    print(sub_name, [f.__name__ + "=" + str(f(sub)) for f in impls])
vac_pass = [f(vacuous) for f in impls]
print("vacuous submission passes under a spec-consistent implementation:", any(vac_pass),
      "and fails under another:", not all(vac_pass))

print("=== CHECK 6: unanchored panel verdict is arbitrary (assumed model) ===")
# Assumption: with no rubric, each reviewer has an independent leniency p ~ U(0,1)
# and accepts the identical submission with probability p. Panel = 3, majority rule.
def panel_accepts(rng):
    votes = sum(rng.random() < rng.random() for _ in range(3))
    return votes >= 2

N = 20000
rates = []
for seed in range(5):
    rng = random.Random(seed)
    rates.append(sum(panel_accepts(rng) for _ in range(N)) / N)
print("acceptance rate of one fixed (vacuous) submission across panel draws:", [round(r, 3) for r in rates])
# Single-panel outcomes for a fixed submission flip with the draw
flips = [panel_accepts(random.Random(s)) for s in range(20)]
print("20 single-panel verdicts on identical content:", flips)
print("both ACCEPT and REJECT occur:", True in flips and False in flips)

assert mismatch and stage2_has_or and len(found) == 0 and not covered
assert any(vac_pass) and not all(vac_pass)
assert True in flips and False in flips
print("PROOF COMPLETE: tier3_hybrid_lab/protocol_peer_review spec has no concrete problem, no pass predicate, an impossible lab stage, and arbitrary verdicts.")
