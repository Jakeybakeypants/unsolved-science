import json
import random
import itertools

SPEC = {
    "id": "SOC-20358",
    "title": "An Interdisciplinary Approach to the Grand Challenges: Tackling the Climate Crisis Using Multisolving",
    "domain": "Social Sciences",
    "field": "Political Science",
    "subfield": "Public Administration & Policy",
    "statement": "Peer-reviewed open frontier (2023, 13 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20358",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

crit = SPEC["verification"]["criteria"].lower()
stmt = SPEC["statement"].lower()

print("=== 1. Does the spec contain any machine-checkable acceptance content? ===")
digits_in_criteria = sum(ch.isdigit() for ch in crit)
cmp_ops = sum(crit.count(op) for op in ["<", ">", "<=", ">=", "==", "at least", "at most", "within", "threshold"])
observable_words = ["error", "metric", "score", "p-value", "effect size", "tolerance", "dataset", "baseline", "rubric", "seed"]
obs_hits = [w for w in observable_words if w in crit or w in stmt]
print("digits in criteria:", digits_in_criteria)
print("comparison/threshold tokens in criteria:", cmp_ops)
print("observable/metric/rubric words found in criteria+statement:", obs_hits)
print("statement poses a concrete question?", "?" in stmt)
print("verifier is pending (no executable verifier):", "pending" in SPEC["verification"]["verifier_repo"])

print("\n=== 2. Truth table of the literal criteria: stage1 AND (lab OR expert) ===")
# The criteria define no instrument, protocol, reviewer qualification, or rubric,
# so every term is a self-attested boolean.
def accepted(stage1, lab, expert):
    return stage1 and (lab or expert)

rows = list(itertools.product([False, True], repeat=3))
for s1, lab, ex in rows:
    print(f"stage1={s1!s:5} lab={lab!s:5} expert={ex!s:5} -> accepted={accepted(s1, lab, ex)}")

print("\n=== 3. A lab assay is meaningless for this domain, so the 'lab' disjunct is dead ===")
lab_applicable = SPEC["domain"] not in ("Social Sciences",)
print("domain:", SPEC["domain"], "/", SPEC["subfield"], "-> lab_confirmation applicable:", lab_applicable)
lab_reachable = [accepted(s1, True, ex) for s1, _, ex in rows if lab_applicable]
effective = [(s1, ex, accepted(s1, False, ex)) for s1 in (False, True) for ex in (False, True)]
print("effective rule with lab impossible: stage1 AND expert ->", effective)
print("=> tier3_hybrid_lab collapses to adapter protocol_peer_review: one unspecified reviewer.")

print("\n=== 4. Content-independence: any payload is judged identically by the spec ===")
random.seed(0)

def make_payload(kind):
    if kind == "good":
        text = "Multisolving policy analysis with cost-benefit tables across climate, health, and equity outcomes."
    elif kind == "empty":
        text = ""
    else:
        text = "".join(random.choice("abcdef xyz") for _ in range(80))
    return {
        "analysis": text,
        "stage1_attested": True,
        "expert_review_attested": True,
    }

def spec_defined_verdict(payload):
    # The ONLY acceptance logic derivable from the spec text: attestation flags.
    # No term in the criteria reads payload['analysis'].
    return accepted(payload["stage1_attested"], False, payload["expert_review_attested"])

verdicts = {}
for kind in ["good", "empty", "garbage"]:
    vs = [spec_defined_verdict(make_payload(kind)) for _ in range(500)]
    verdicts[kind] = sum(vs) / len(vs)
print("acceptance rate by payload kind:", json.dumps(verdicts))
assert verdicts["good"] == verdicts["empty"] == verdicts["garbage"] == 1.0

print("\n=== 5. Also: no unique target problem (statement is a catalog template) ===")
template_markers = ["ready for anti-loophole formalization", "peer-reviewed open frontier"]
print("template markers present:", [m for m in template_markers if m in stmt])
print("title names a topic ('multisolving') but not a falsifiable claim or optimisation target.")

print("\nRESULT: spec accepts empty/garbage and good payloads equally (rate 1.0); the lab disjunct is inapplicable;")
print("no quantitative criterion, rubric or verifier exists -> tier/adapter/criteria mismatch confirmed.")
