import json

SPEC = {
    "id": "LIFE-20098",
    "title": "Grand Challenges on HIV/AIDS in China - The 5th Symposium, Yunnan 2024",
    "domain": "Life Sciences",
    "subfield": "Virology & Medical Microbiology",
    "statement": "Peer-reviewed open frontier (2025, 17 citations) in Biomedical Sciences > Virology & Medical Microbiology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/life-20098",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
    "bounty": 0,
}

stmt = SPEC["statement"].lower()
crit = SPEC["criteria"].lower()

# 1. Statement never names the disease, pathogen, population or any endpoint.
topic_terms = ["hiv", "aids", "virus", "viral", "china", "antiretroviral", "transmission", "incidence", "cure", "vaccine"]
hits = [t for t in topic_terms if t in stmt]
print("topic terms present in statement:", hits)

# 2. Statement and criteria contain no quantitative target (metric, threshold, dataset, units).
metric_terms = ["%", "auc", "p-value", "threshold", "ic50", "dataset", "cohort", "tolerance", "error", "rate", "count", "copies"]
metric_hits = [m for m in metric_terms if m in stmt or m in crit]
print("metric/dataset terms present:", metric_hits)

# 3. Source is a multi-topic symposium report: title alone signals no single problem.
print("title is symposium report, not a problem:", "symposium" in SPEC["title"].lower())

# 4. Statement is a catalog template: only the field names vary; swap them to get another problem's text.
template = "Peer-reviewed open frontier ({y}, {c} citations) in Biomedical Sciences > {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
other = template.format(y=2025, c=17, s="Virology & Medical Microbiology")
print("statement reproduced exactly by template:", other.lower() == stmt)

# 5. Verifier is pending and adapter is human peer review: any text passes a structural check.
def structural_verifier(sub):
    # Best a machine can do for protocol_peer_review without a spec: shape checks.
    return isinstance(sub.get("protocol"), str) and len(sub["protocol"]) > 0

good = {"protocol": "Sequence 1000 HIV-1 genomes, fit phylogeny, validate with cohort data."}
nonsense = {"protocol": "x"}
unrelated = {"protocol": "Measure the albedo of Mars."}
res = [structural_verifier(s) for s in (good, nonsense, unrelated)]
print("structural verifier accepts [good, nonsense, unrelated]:", res)
print("verifier_repo is pending placeholder:", "pending" in SPEC["verifier_repo"])

# 6. Stage 1 'in-silico screening' has no screened object, input or pass rule; stage 2 allows 'or expert review'.
stage1_defined = any(k in crit for k in ["library", "compound", "sequence", "model", "score"])
print("stage-1 object/score defined:", stage1_defined)
print("stage-2 can be satisfied by 'expert review' alone (no lab needed):", "or expert review" in crit)

flaws = (not hits or len(hits) < 2) and not metric_hits and not stage1_defined and all(res)
print("LOOPHOLE CONFIRMED:", flaws)
assert flaws
print(json.dumps({"id": SPEC["id"], "concrete_problem": False, "machine_checkable": False}))
