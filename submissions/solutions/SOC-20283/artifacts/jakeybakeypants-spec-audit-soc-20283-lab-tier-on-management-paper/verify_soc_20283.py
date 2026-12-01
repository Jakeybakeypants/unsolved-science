import math
import random

# Spec of SOC-20283, copied from the catalog entry.
SPEC = {
    "title": "Fit for addressing grand challenges? A process model for effective accountability relationships within multi-stakeholder initiatives in developing countries",
    "domain": "Social Sciences",
    "field": "Business & Management",
    "subfield": "Strategic Management",
    "statement": "Peer-reviewed open frontier (2020, 28 citations) in Business & Management > Strategic Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20283",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

print("=== Check 1: tier/domain mismatch ===")
wet_lab_terms = ["cell", "assay", "protein", "molecule", "sample", "reagent", "mouse", "spectra", "synthesis", "patient"]
text = (SPEC["title"] + " " + SPEC["statement"]).lower()
hits = [t for t in wet_lab_terms if t in text]
print("tier:", SPEC["verification"]["tier"], "| domain:", SPEC["domain"], "/", SPEC["subfield"])
print("wet-lab vocabulary hits in title+statement:", hits, "count =", len(hits))
assert len(hits) == 0
print("-> 'experimental lab confirmation' has no physical referent for a management process model.")

print()
print("=== Check 2: literal criteria make the lab stage optional ===")

def literal_verifier(sub):
    # criteria: stage1 (screening) followed by (lab confirmation OR expert review)
    stage1 = bool(sub["analytical_screen_done"])
    stage2 = bool(sub["lab_confirmation"]) or bool(sub["expert_review_pass"])
    return stage1 and stage2

no_lab_sub = {"analytical_screen_done": True, "lab_confirmation": False, "expert_review_pass": True}
print("submission with lab_confirmation=False, expert_review=True passes:", literal_verifier(no_lab_sub))
assert literal_verifier(no_lab_sub) is True
print("-> The 'tier3_hybrid_lab' label is vacuous: the lab stage is never required.")

print()
print("=== Check 3: no observable/parameters, so verdict is independent of claim truth ===")
required_fields = ["observable", "units", "dataset_or_sample_frame", "effect_size_threshold",
                   "null_model", "reviewer_rubric", "n_reviewers_and_quorum", "construct_operationalization"]
v = SPEC["verification"]
blob = " ".join(str(x) for x in v.values()).lower()
present = [f for f in required_fields if f.replace("_", " ") in blob or f in blob]
print("identifiability fields present in verification block: %d / %d" % (len(present), len(required_fields)))
assert len(present) == 0

# Because nothing is measured, the screen can only check a self-reported flag.
# A claim and its exact negation receive identical verdicts.
random.seed(20283)
claims = [
    ("Accountability relationships increase MSI effectiveness", "Accountability relationships decrease MSI effectiveness"),
    ("Process model P explains MSI outcomes", "Process model P does not explain MSI outcomes"),
    ("Upward accountability dominates in developing countries", "Upward accountability never dominates in developing countries"),
]

def make_submission(claim):
    # Contributor-controlled booleans; nothing ties them to the content of the claim.
    return {"claim": claim, "analytical_screen_done": True, "lab_confirmation": False, "expert_review_pass": True}

N = 1000
pass_claim = pass_neg = 0
for _ in range(N):
    c, n = random.choice(claims)
    pass_claim += literal_verifier(make_submission(c))
    pass_neg += literal_verifier(make_submission(n))
print("pass rate for claims: %.3f | pass rate for their negations: %.3f" % (pass_claim / N, pass_neg / N))
assert pass_claim == N and pass_neg == N

# Mutual information between verdict and claim-truth: both verdicts are always True, so it is 0 bits.
def entropy(p):
    return 0.0 if p in (0.0, 1.0) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))

p_pass = (pass_claim + pass_neg) / (2 * N)
mi = entropy(p_pass) - 0.5 * entropy(pass_claim / N) - 0.5 * entropy(pass_neg / N)
print("mutual information(verdict; claim truth) = %.6f bits" % mi)
assert abs(mi) < 1e-12

print()
print("=== Check 4: verifier is a placeholder ===")
print("verifier_repo:", v["verifier_repo"], "| adapter:", v["adapter"], "| compute_runs_on:", v["compute_runs_on"])
assert "pending" in v["verifier_repo"]
print("-> The adapter is human peer review with no rubric, and the verifier directory is 'pending', so nothing is machine-checkable.")

print()
print("PROOF COMPLETE: wrong tier for the domain, optional lab stage, 0/8 identifiability fields, 0-bit verdict discrimination.")
