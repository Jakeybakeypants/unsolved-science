import math
import random

# Spec audit repro for SOC-20658 (stdlib only).
# Part 1: the verification block has no concrete, checkable acceptance rule.
# Part 2: with that missing rule, a 'replication' of rigidity -> extremism
#         susceptibility passes on pure noise far more often than the nominal 5%.

spec = {
    "title": "Susceptibility to violent extremism and cognitive rigidity: Registered replication, corroboration and open questions for criminological research and practice",
    "statement": "Peer-reviewed open frontier (2022, 5 citations) in Political Science > Security & Conflict Studies. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20658",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

text = (spec["statement"] + " " + spec["criteria"]).lower()
required_terms = ["effect size", "alpha", "sample size", "power", "preregist",
                  "confidence interval", "scale", "outcome", "threshold",
                  "equivalence", "correction", "cronbach", "r ="]
missing = [t for t in required_terms if t not in text]
has_digit_threshold = any(ch.isdigit() for ch in spec["criteria"])
print("Part 1: spec inspection")
print("  tier/adapter:", spec["tier"], "/", spec["adapter"])
print("  verifier_repo is pending placeholder:", "pending" in spec["verifier_repo"])
print("  criteria contains any numeric threshold:", has_digit_threshold)
print("  required replication terms missing: %d of %d" % (len(missing), len(required_terms)))
print("  'or expert review' makes the lab stage optional:", " or expert review" in spec["criteria"])
assert len(missing) == len(required_terms) and not has_digit_threshold

# Part 2: forking-paths simulation under the global null (no true association).
rng = random.Random(20658)
N = 100            # respondents
K_RIGID = 5        # candidate cognitive-rigidity operationalizations
M_OUT = 3          # candidate susceptibility-to-extremism operationalizations
SIMS = 400
Z_CRIT = 1.6449    # one-sided alpha = .05 (Fisher z approximation)


def std(v):
    m = sum(v) / len(v)
    s = math.sqrt(sum((x - m) ** 2 for x in v))
    return [(x - m) / s for x in v]


def zstat(a, b):
    r = sum(x * y for x, y in zip(a, b))
    r = max(min(r, 0.999999), -0.999999)
    return math.atanh(r) * math.sqrt(N - 3), r


primary_hits = 0
flex_hits = 0
for _ in range(SIMS):
    rig = [std([rng.gauss(0, 1) for _ in range(N)]) for _ in range(K_RIGID)]
    out = [std([rng.gauss(0, 1) for _ in range(N)]) for _ in range(M_OUT)]
    # Pre-specified single pair: the honest registered test.
    z0, _r = zstat(rig[0], out[0])
    if z0 > Z_CRIT:
        primary_hits += 1
    # Unconstrained spec: any operationalization pair yielding a positive significant
    # association is declared 'replicated/corroborated'.
    if any(zstat(a, b)[0] > Z_CRIT for a in rig for b in out):
        flex_hits += 1

primary_rate = primary_hits / SIMS
flex_rate = flex_hits / SIMS
analytic = 1 - 0.95 ** (K_RIGID * M_OUT)
print("Part 2: null-data 'replication' pass rates (n=%d, %d sims)" % (N, SIMS))
print("  single pre-specified pair false-positive rate: %.3f (nominal 0.05)" % primary_rate)
print("  any of %d operationalization pairs 'replicates':  %.3f (independent-test analytic %.3f)" % (K_RIGID * M_OUT, flex_rate, analytic))
print("  inflation factor: %.1fx" % (flex_rate / max(primary_rate, 1e-9)))
assert primary_rate < 0.12
assert flex_rate > 0.35
print("RESULT: criteria fix no measure, outcome, alpha, or pass rule, so pure noise can be 'corroborated' in the majority of runs.")
