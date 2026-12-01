import hashlib
import json

SPEC = {
    "id": "SOC-20610",
    "title": "Reporting from the front: First-hand experiences, dilemmas and open questions",
    "domain": "Social Sciences",
    "subfield": "Mass Communication & Journalism",
    "statement": "Peer-reviewed open frontier (2017, 18 citations) in Communication & Media Studies > Mass Communication & Journalism. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20610",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

# 1. The criteria text is domain-agnostic: no overlap with the title or subfield vocabulary.
domain_terms = {"reporting", "front", "journalism", "journalist", "journalists", "media",
                "war", "conflict", "trauma", "news", "dilemmas", "ethics", "experiences"}
crit_words = set(w.strip(".,:;/-").lower() for w in SPEC["criteria"].split())
overlap = crit_words & domain_terms
print("domain-term overlap in criteria:", sorted(overlap), "count =", len(overlap))

# 2. No quantitative acceptance condition: the only digits in statement+criteria are year and citation count.
text = SPEC["statement"] + " " + SPEC["criteria"]
digits = "".join(c if c.isdigit() else " " for c in text).split()
print("numeric tokens in statement+criteria:", digits, "(year / citation count only; no threshold, metric, or sample size)")

# 3. Build the most literal verifier derivable from the criteria.
#    Stage 1: deterministic 'reproducible screening' script (no metric, so determinism is the only checkable property).
#    Stage 2: 'experimental lab confirmation OR expert review' (self-reported flag; no panel, rubric, or identity).
def literal_verifier(sub):
    out1 = sub["script_output"]
    out2 = sub["script_output"]  # rerun of a deterministic script
    stage1 = hashlib.sha256(out1.encode()).hexdigest() == hashlib.sha256(out2.encode()).hexdigest()
    stage2 = bool(sub.get("lab_confirmation")) or bool(sub.get("expert_review"))
    return stage1 and stage2

# Mutually contradictory claims about the source paper's open question, plus a nonsense one.
subs = [
    {"claim": "First-hand front-line reporting increases journalist trauma",
     "script_output": "42", "expert_review": True},
    {"claim": "Front-line reporting DECREASES journalist trauma",
     "script_output": "42", "expert_review": True},
    {"claim": "Prime numbers are journalism",
     "script_output": "", "expert_review": True},
]
res = [literal_verifier(s) for s in subs]
for s, r in zip(subs, res):
    print("PASS" if r else "FAIL", "<-", s["claim"])

# 4. Contradictory pair both accepted -> zero discriminative power.
contradiction_accepted = res[0] and res[1]
print("contradictory claims both accepted:", contradiction_accepted)

# 5. Quantify: 1000 deterministic synthetic submissions with arbitrary claim text.
n_pass = 0
for i in range(1000):
    sub = {"claim": "arbitrary claim %d" % i, "script_output": str(i * 7919 % 101), "expert_review": True}
    n_pass += literal_verifier(sub)
print("pass rate over 1000 arbitrary claims: %d/1000" % n_pass)

# 6. Tier/adapter mismatch: tier3 demands a lab, adapter is peer review, no wet-lab observable exists.
wet_lab_terms = {"assay", "cell", "protein", "sample", "reagent", "organism", "concentration"}
print("wet-lab observables definable for this subfield:", bool(wet_lab_terms & set(text.lower().split())))
print("verifier is a 'pending' placeholder:", "pending" in SPEC["verifier_repo"])

assert len(overlap) == 0 and contradiction_accepted and n_pass == 1000
print("RESULT: spec has no problem-specific constraint; any self-asserted 'expert review' passes, including contradictory claims.")
