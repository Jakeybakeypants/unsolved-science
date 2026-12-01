import itertools
import math
import random

SPEC = {
    "id": "LIFE-20119",
    "title": "The grand challenge of great ape health and conservation in the anthropocene",
    "statement": "Peer-reviewed open frontier (2017, 11 citations) in Veterinary Medicine > Veterinary Infectious Disease, Zoonoses & One Health. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/life-20119",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

print("=== CHECK 1: does the spec contain any measurable, falsifiable content? ===")
text = (SPEC["statement"] + " " + SPEC["criteria"]).lower()
n_digits_criteria = sum(ch.isdigit() for ch in SPEC["criteria"])
required_terms = ["threshold", "metric", "endpoint", "species", "dataset", "p-value",
                  "effect size", "sample size", "baseline", "prevalence", "mortality",
                  "pathogen", "gorilla", "chimpanzee", "orangutan", "bonobo", "null"]
missing = [t for t in required_terms if t not in text]
print("digits in criteria (numeric thresholds):", n_digits_criteria)
print("required identifiability terms absent: %d of %d" % (len(missing), len(required_terms)))
assert n_digits_criteria == 0
assert len(missing) == len(required_terms)

print()
print("=== CHECK 2: logical structure 'screen followed by lab OR expert review' ===")
# Literal reading: PASS = screen_ok AND (lab_confirmed OR expert_review_ok)
# The adapter is protocol_peer_review, so only the human-opinion branch is ever machine-routable.
def literal_pass(screen_ok, lab, expert):
    return screen_ok and (lab or expert)

pass_without_lab = 0
pass_total = 0
for screen_ok, lab, expert in itertools.product([False, True], repeat=3):
    if literal_pass(screen_ok, lab, expert):
        pass_total += 1
        if not lab:
            pass_without_lab += 1
            print("  PASSES with NO lab experiment: screen=%s lab=%s expert=%s" % (screen_ok, lab, expert))
print("passing combinations: %d, of which lab-free: %d" % (pass_total, pass_without_lab))
assert pass_without_lab >= 1
# 'in-silico / analytical' is also a disjunction, and neither arm is defined.
print("Tier is tier3_hybrid_lab, yet the lab stage is optional, so the tier label is not enforced by the criteria.")
print("verifier_repo is 'pending', so there is no executable check for the screening stage.")

print()
print("=== CHECK 3: undefined 'screening' metric allows forking-path false positives ===")
# Simulate pure null data: two populations of apes with IDENTICAL health outcome distributions.
# The criteria do not fix which metric is screened, so a submitter can pick the best of K metrics.
n = 12
K = 20
trials = 2000
rng = random.Random(20119)
se = math.sqrt(2.0 / n)
hit_any = 0
hit_first = 0
for _ in range(trials):
    best = 0.0
    first = None
    for k in range(K):
        a = sum(rng.gauss(0, 1) for _ in range(n)) / n
        b = sum(rng.gauss(0, 1) for _ in range(n)) / n
        z = abs(a - b) / se
        if k == 0:
            first = z
        if z > best:
            best = z
    if best > 1.96:
        hit_any += 1
    if first > 1.96:
        hit_first += 1
rate_any = hit_any / trials
rate_first = hit_first / trials
expected = 1 - 0.95 ** K
print("null datasets (zero true effect): %d, candidate metrics K=%d" % (trials, K))
print("false-positive rate, single pre-specified metric: %.3f (nominal 0.05)" % rate_first)
print("false-positive rate, best-of-%d metrics: %.3f (theory %.3f)" % (K, rate_any, expected))
assert rate_first < 0.08
assert rate_any > 0.55

print()
print("=== CHECK 4: fixed-seed cherry-picking of a single pre-specified metric ===")
seeds_tried = 0
found = None
for seed in range(1000):
    seeds_tried += 1
    r = random.Random(seed)
    a = sum(r.gauss(0, 1) for _ in range(n)) / n
    b = sum(r.gauss(0, 1) for _ in range(n)) / n
    if abs(a - b) / se > 1.96:
        found = seed
        break
print("first seed giving a 'significant' null effect: %s after %d tries" % (found, seeds_tried))
assert found is not None and found < 200

print()
print("RESULT: the spec has no measurable endpoint, lab confirmation is optional, and the screening stage is gameable on null data.")
print("Any submission can reach 'PASS' with a narrative plus an expert-review opinion, regardless of scientific truth.")
