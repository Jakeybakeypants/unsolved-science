import json
import random

SPEC = {
    "id": "SOC-20304",
    "title": "Governing Technosciences in the Age of Grand Challenges: A European Historical Perspective on the Entanglement of Science, Technology, Diplomacy, and Democracy",
    "domain": "Social Sciences",
    "field": "Political Science",
    "subfield": "International Relations",
    "statement": "Peer-reviewed open frontier (2020, 21 citations) in Political Science > International Relations. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20304",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

crit = SPEC["verification"]["criteria"].lower()
stmt = SPEC["statement"].lower()

print("=== Static checks on SOC-20304 spec ===")
n_digits = sum(ch.isdigit() for ch in crit)
print("numeric thresholds/tolerances in criteria:", n_digits)
quant_words = ["error", "tolerance", "threshold", "p-value", "kappa", "score", "rubric", "n >=", "%"]
print("quantitative/rubric terms in criteria:", [w for w in quant_words if w in crit])
print("statement contains a question/claim/object to prove:", ("?" in stmt) or ("prove" in stmt) or ("show that" in stmt))
print("verifier_repo is a pending stub:", "pending" in SPEC["verification"]["verifier_repo"])
print("tier requires lab ('lab' in tier):", "lab" in SPEC["verification"]["tier"])
print("domain/field/subfield:", SPEC["domain"], "/", SPEC["field"], "/", SPEC["subfield"])
print("'experimental lab confirmation' offered as an OR-branch with 'expert review':",
      "experimental lab confirmation or expert review" in crit)
print("unspecified 'expert' definition / count / rubric:", "rubric" not in crit and "panel" not in crit)
print()

# Literal verifier: implements ONLY what the criteria text defines.
# Stage 1: 'reproducible in-silico / analytical screening' -> no observable, no
#          reference output, no metric: only a self-attested flag can be read.
# Stage 2: 'lab confirmation OR expert review' -> a self-attested reviewer string.
def literal_verifier(payload):
    stage1 = bool(payload.get("screening_reproduced", False))
    stage2 = bool(payload.get("lab_confirmation") or payload.get("expert_review"))
    return stage1 and stage2

rng = random.Random(0)

def junk_text(n):
    return "".join(rng.choice("abcdefghij klmnop") for _ in range(n))

# Contributions with opposite, mutually contradictory 'conclusions' and pure noise.
contribs = []
for i in range(1000):
    contribs.append({
        "claim": junk_text(40),
        "screening_reproduced": True,
        "expert_review": "reviewer-" + str(i),
    })
contribs.append({"claim": "Grand-challenge governance strengthens democracy",
                 "screening_reproduced": True, "expert_review": "x"})
contribs.append({"claim": "Grand-challenge governance destroys democracy",
                 "screening_reproduced": True, "expert_review": "x"})
contribs.append({"claim": "", "screening_reproduced": True, "lab_confirmation": "n/a"})

accepted = sum(literal_verifier(c) for c in contribs)
print("=== Literal-criteria verifier on", len(contribs), "contributions ===")
print("accepted:", accepted, "/", len(contribs))
print("random noise claims accepted:", sum(literal_verifier(c) for c in contribs[:1000]), "/ 1000")
print("contradictory claims both accepted:", literal_verifier(contribs[1000]) and literal_verifier(contribs[1001]))
print("empty claim accepted:", literal_verifier(contribs[1002]))

# Decision depends only on self-attested flags, never on the claim content:
vals = {literal_verifier(dict(c, claim=junk_text(10))) for c in contribs}
print("set of verdicts over varied content (single value => content-independent):", vals)

# Two equally valid 'expert reviewers' with different unstated cutoffs disagree
# on the same set of submissions -> ground truth is not identifiable.
quality = [rng.random() for _ in range(1000)]
A = [q > 0.3 for q in quality]
B = [q > 0.8 for q in quality]
dis = sum(a != b for a, b in zip(A, B)) / 1000
print("disagreement between two reviewers under an unspecified cutoff: %.1f%%" % (100 * dis))

assert n_digits == 0
assert accepted == len(contribs)
assert len(vals) == 1
assert dis > 0.3
print("\nPROOF: criteria are content-independent, lack any rubric/threshold, require a lab")
print("for a historical/political-science essay, and the verifier is a pending stub.")
