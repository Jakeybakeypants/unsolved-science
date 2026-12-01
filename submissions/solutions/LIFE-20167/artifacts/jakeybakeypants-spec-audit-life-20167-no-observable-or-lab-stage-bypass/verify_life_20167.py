import hashlib
import json
import math

spec = {
    "id": "LIFE-20167",
    "title": "Twenty-Year Experience with Early Surgery for Craniosynostosis: II. The Craniofacial Synostosis Syndromes and Pansynostosis\u2014Results and Unsolved Problems",
    "subfield": "Genetics & Genomic Medicine",
    "statement": "Peer-reviewed open frontier (1995, 183 citations) in Biomedical Sciences \u203a Genetics & Genomic Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/life-20167",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}


def toks(s):
    out = []
    for w in s.lower().replace(",", " ").replace("(", " ").replace(")", " ").replace(".", " ").split():
        w = w.strip()
        if w:
            out.append(w)
    return out


# ---- Check 1: the problem statement/criteria contain no scientific observable or threshold
domain_terms = ["craniosynost", "surgery", "surgical", "pansynostosis", "crouzon", "apert",
                "pfeiffer", "intracranial", "reoperation", "cognitive", "mutation", "fgfr"]
text = (spec["statement"] + " " + spec["criteria"]).lower()
hits_stmt = [t for t in domain_terms if t in text]
hits_title = [t for t in domain_terms if t in spec["title"].lower()]
numbers = [t for t in toks(text) if any(c.isdigit() for c in t)]
print("domain terms in statement+criteria:", hits_stmt)
print("domain terms in title only        :", hits_title)
print("numeric tokens in statement+criteria:", numbers, "(only catalog metadata: year, citations)")
assert hits_stmt == []
assert set(numbers) == {"1995", "183"}

# ---- Check 2: literal reading of the criteria is non-discriminative.
# Stage 1 = 'reproducible analysis' (deterministic output twice).
# Stage 2 = 'experimental lab confirmation OR expert review' (a disjunction).


def stage1_reproducible(analysis):
    a = hashlib.sha256(json.dumps(analysis(), sort_keys=True).encode()).hexdigest()
    b = hashlib.sha256(json.dumps(analysis(), sort_keys=True).encode()).hexdigest()
    return a == b


def stage2(sub):
    return bool(sub.get("lab_confirmation")) or bool(sub.get("expert_review_ok"))


def literal_verifier(sub):
    return stage1_reproducible(sub["analysis"]) and stage2(sub)


subs = {
    "A_claims_early_surgery_cuts_reoperation_90pct": {
        "analysis": lambda: {"claim": "early surgery reduces reoperation by 90%"},
        "lab_confirmation": None, "expert_review_ok": True},
    "B_claims_opposite_effect": {
        "analysis": lambda: {"claim": "early surgery increases reoperation by 90%"},
        "lab_confirmation": None, "expert_review_ok": True},
    "C_constant_null_output_no_science": {
        "analysis": lambda: {"x": 0},
        "lab_confirmation": None, "expert_review_ok": True},
}
verdicts = {k: literal_verifier(v) for k, v in subs.items()}
for k, v in verdicts.items():
    print(f"{k:50s} -> pass={v}  (no lab data supplied)")
p = sum(verdicts.values()) / len(verdicts)
H = 0.0 if p in (0.0, 1.0) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))
print(f"pass rate={p:.2f}, verdict entropy={H:.2f} bits (0 bits = verifier carries no information)")
assert all(verdicts.values())

# mutually contradictory claims A and B both pass
assert verdicts["A_claims_early_surgery_cuts_reoperation_90pct"] and verdicts["B_claims_opposite_effect"]

# ---- Check 3: tier requires a lab stage, but no verifier exists and lab stage is optional
print("tier:", spec["tier"], "| verifier_repo:", spec["verifier_repo"])
assert "pending" in spec["verifier_repo"]
assert " or expert review" in spec["criteria"]
print("PROOF: criteria define no observable/threshold; lab confirmation is bypassable via 'or expert review'; contradictory claims both pass.")
