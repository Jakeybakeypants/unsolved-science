import math
import random

# Pure standard library (no numpy/scipy needed).
# Audit of HLTH-20223: tier3_hybrid_lab / protocol_peer_review for
# 'Management of functional dyspepsia: Unsolved problems and new perspectives'.
#
# Spec facts (from the catalog record):
#   verification.tier      = tier3_hybrid_lab
#   verification.adapter   = protocol_peer_review  (no machine verifier)
#   verification.verifier_repo = verifiers/pending/hlth-20223  (pending)
#   verification.criteria  = 'Two-stage validation: in-silico / analytical screening
#                             followed by experimental lab confirmation OR expert review.'
#   statement = generic template; no endpoint, population, effect size, alpha, N.

# ---------------------------------------------------------------
# Part 1: the literal criteria are a disjunction -> lab stage optional
# ---------------------------------------------------------------
def literal_gate(stage1_screen_passed, lab_confirmed, expert_review_passed):
    # Literal reading of 'lab confirmation or expert review'
    return stage1_screen_passed and (lab_confirmed or expert_review_passed)

def intended_tier3_gate(stage1_screen_passed, lab_confirmed, expert_review_passed):
    # What a tier3_hybrid_lab label implies: a wet/clinical stage is mandatory
    return stage1_screen_passed and lab_confirmed

lit = literal_gate(True, False, True)
intended = intended_tier3_gate(True, False, True)
print('Part 1: submission with NO lab/clinical data, only expert review')
print('  literal criteria accept :', lit)
print('  tier3 intent accepts    :', intended)
assert lit and not intended

# ---------------------------------------------------------------
# Part 2: no primary endpoint is defined -> outcome switching
# Functional dyspepsia has many symptom endpoints (epigastric pain,
# burning, postprandial fullness, early satiety, nausea, bloating,
# global relief, Rome III PDS/EPS subtype responses, ...).
# Simulate a treatment with ZERO true effect (pure placebo vs placebo).
# The in-silico 'screen' accepts if ANY endpoint is nominally p<0.05.
# ---------------------------------------------------------------
rng = random.Random(20223)
N_PER_ARM = 60
TRIALS = 20000
Z_CRIT = 1.959964  # two-sided alpha=0.05
SE_MEAN = 1.0 / math.sqrt(N_PER_ARM)  # exact sampling sd of an arm mean (unit variance)
SE_DIFF = math.sqrt(2.0) * SE_MEAN

def null_trial_any_hit(k):
    for _ in range(k):
        m_trt = rng.gauss(0.0, SE_MEAN)
        m_pbo = rng.gauss(0.0, SE_MEAN)
        z = (m_trt - m_pbo) / SE_DIFF
        if abs(z) > Z_CRIT:
            return True
    return False

print('\nPart 2: false-positive rate of a null (zero-effect) therapy')
print('  k_endpoints  simulated_accept  analytic 1-(0.95)^k')
rates = {}
for k in (1, 3, 6, 12):
    hits = sum(null_trial_any_hit(k) for _ in range(TRIALS))
    rate = hits / TRIALS
    analytic = 1.0 - 0.95 ** k
    rates[k] = rate
    print('  %11d  %16.4f  %19.4f' % (k, rate, analytic))

assert abs(rates[1] - 0.05) < 0.01
assert rates[6] > 0.22
assert rates[12] > 0.40

# Part 3: placebo-response drift. FD trials have high placebo response, so an
# unspecified comparator/baseline lets an uncontrolled (single-arm) pre/post
# 'improvement' pass.
placebo_response = 0.35  # typical order of magnitude in FD trials
n = 40
single_arm_pass = 0
reps = 20000
for _ in range(reps):
    responders = sum(1 for _ in range(n) if rng.random() < placebo_response)
    # one-sided test vs a naive 20% 'no-benefit' threshold, normal approx
    p0 = 0.20
    z = (responders / n - p0) / math.sqrt(p0 * (1 - p0) / n)
    if z > 1.645:
        single_arm_pass += 1
print('\nPart 3: inert therapy, single-arm, 35%% placebo response, n=40')
print('  accepted as beneficial vs naive 20%% threshold: %.3f' % (single_arm_pass / reps))
assert single_arm_pass / reps > 0.5

print('\nCONCLUSION: the spec has no fixed primary endpoint, alpha, multiplicity rule,')
print('comparator, or N, and its criteria make the lab stage optional; a null therapy')
print('is accepted ~%.0f%% of the time at k=12 endpoints.' % (100 * rates[12]))
