import json
import math
import random

SPEC = {
    "id": "HLTH-20203",
    "title": "Unsolved problems and future perspectives of hepatitis B virus vaccination",
    "statement": "Peer-reviewed open frontier (2015, 61 citations) in Medicine & Clinical Sciences > Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/hlth-20203",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

# ---------------------------------------------------------------
# Part 1: static audit of the spec text
# ---------------------------------------------------------------
crit = SPEC["verification"]["criteria"]
text = (crit + " " + SPEC["statement"]).lower()
endpoint_terms = ["anti-hbs", "miu", "titer", "seroprotect", "seroconver", "threshold",
                  "p<", "p <", "%", "dose", "cohort", "endpoint", "non-inferior",
                  "alpha", "sample size", "effect size", "hbsag", "booster", "nonrespon"]
found_terms = [t for t in endpoint_terms if t in text]
has_digit_in_criteria = any(ch.isdigit() for ch in crit)
print("criteria text:", crit)
print("numeric characters in criteria:", has_digit_in_criteria)
print("measurable-endpoint terms found in statement+criteria:", found_terms)
print("stage-2 is a disjunction ('or'):", " or " in crit)
print("verifier_repo is pending placeholder:", "pending" in SPEC["verification"]["verifier_repo"])
assert not has_digit_in_criteria and not found_terms
assert " or " in crit

# ---------------------------------------------------------------
# Part 2: literal verifier = only thing the criteria text can check
#   stage 1: output reproducible (same script run twice -> same result)
#   stage 2: lab confirmation OR expert review (any one)
# There is no endpoint, hypothesis, effect size, or test defined.
# ---------------------------------------------------------------
def literal_verifier(sub):
    stage1 = sub["run"]() == sub["run"]()
    stage2 = bool(sub["lab_confirmation"]) or bool(sub["expert_review"])
    return stage1 and stage2

N = 30            # subjects per arm
P_SERO = 0.90     # TRUE seroprotection prob, identical in both arms (null effect)

def simulate(seed):
    rng = random.Random(seed)
    booster = sum(rng.random() < P_SERO for _ in range(N))
    control = sum(rng.random() < P_SERO for _ in range(N))
    return booster, control

def zstat(seed):
    x1, x2 = simulate(seed)
    p = (x1 + x2) / (2 * N)
    se = math.sqrt(p * (1 - p) * (2.0 / N))
    if se == 0:
        return 0.0
    return (x1 / N - x2 / N) / se

Z_CRIT = 1.645  # one-sided 5%
seeds = range(5000)
zs = [zstat(s) for s in seeds]
pos = [s for s, z in zip(seeds, zs) if z >= Z_CRIT]
neg = [s for s, z in zip(seeds, zs) if z <= -Z_CRIT]
print("\nNULL world: both arms have true seroprotection", P_SERO, "(no booster effect)")
print("seeds out of 5000 where booster 'significantly better':", len(pos),
      "(%.1f%%)" % (100.0 * len(pos) / 5000))
print("seeds out of 5000 where booster 'significantly worse' :", len(neg))
assert pos and neg

s_good, s_bad = pos[0], neg[0]
sub_good = {"run": lambda: simulate(s_good), "lab_confirmation": False, "expert_review": True}
sub_bad = {"run": lambda: simulate(s_bad), "lab_confirmation": False, "expert_review": True}

r_good = literal_verifier(sub_good)
r_bad = literal_verifier(sub_bad)
print("\nSubmission A (fixed seed %d): counts booster/control = %s, z=%.2f -> claims 'booster improves HBV seroprotection'; literal verifier PASS=%s"
      % (s_good, simulate(s_good), zstat(s_good), r_good))
print("Submission B (fixed seed %d): counts booster/control = %s, z=%.2f -> claims 'booster worsens HBV seroprotection'; literal verifier PASS=%s"
      % (s_bad, simulate(s_bad), zstat(s_bad), r_bad))
assert r_good and r_bad

# A third submission with no scientific content at all also passes.
sub_empty = {"run": lambda: 0, "lab_confirmation": None, "expert_review": "one reviewer said ok"}
r_empty = literal_verifier(sub_empty)
print("Submission C (constant function, no science, single 'expert' ok): PASS=%s" % r_empty)
assert r_empty

print("\nRESULT: contradictory, seed-cherry-picked, and content-free submissions all satisfy the stated criteria;")
print("the spec defines no endpoint, estimand, threshold, pre-registration, or mandatory lab stage,")
print("so tier3_hybrid_lab/protocol_peer_review cannot discriminate real from spurious claims.")
print(json.dumps({"pass_A": r_good, "pass_B": r_bad, "pass_C": r_empty, "false_pos_rate": len(pos) / 5000.0}))
