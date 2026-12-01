import math
import random

SPEC = {
    'title': 'Aortic Root Surgery in Adults: An Unsolved Problem',
    'statement': 'Peer-reviewed open frontier (2023, 1 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20367',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# ---- Part 1: the spec names no endpoint / population / comparator / threshold ----
REQUIRED_TERMS = [
    'endpoint', 'mortality', 'survival', 'reoperation', 'threshold', 'alpha',
    'p-value', 'sample size', 'cohort', 'comparator', 'hazard', 'follow-up',
    'effect size', 'bentall', 'david', 'valve-sparing', 'marfan', 'registry',
    'power', 'multiplicity', 'bonferroni', 'pre-regist', 'rubric', 'seed',
]
text = (SPEC['title'] + ' ' + SPEC['statement'] + ' ' + SPEC['criteria']).lower()
present = [t for t in REQUIRED_TERMS if t in text]
print('Part 1: required spec elements found in title+statement+criteria:', present)
print('Part 1: missing', len(REQUIRED_TERMS) - len(present), 'of', len(REQUIRED_TERMS), 'elements')
assert present == []
print('Part 1: verifier_repo is a pending placeholder:', SPEC['verifier_repo'])
print('Part 1: tier3 demands wet-lab confirmation but the topic is a surgical/clinical question;')
print('        either stage can be satisfied by "expert review" with no rubric (the OR branch).')

# ---- Part 2: undefined endpoint => forking paths inflate false positives ----
SQRT2 = math.sqrt(2.0)


def pval(x1, n1, x2, n2):
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1.0 / n1 + 1.0 / n2))
    if se == 0:
        return 1.0
    z = (x1 / n1 - x2 / n2) / se
    return math.erfc(abs(z) / SQRT2)


def draw(rng, n, p):
    x = round(rng.gauss(n * p, math.sqrt(n * p * (1 - p))))
    return max(0, min(n, x))


N = 200
P0 = 0.08          # identical event rate in both arms: NO true effect exists
# 4 procedures/techniques x 5 outcomes = 20 unconstrained comparisons
K = 20
REPS = 3000
rng = random.Random(12345)
any_sig = 0
any_sig_bonf = 0
for _ in range(REPS):
    ps = [pval(draw(rng, N, P0), N, draw(rng, N, P0), N) for _ in range(K)]
    if min(ps) < 0.05:
        any_sig += 1
    if min(ps) < 0.05 / K:
        any_sig_bonf += 1
fwer = any_sig / REPS
fwer_b = any_sig_bonf / REPS
print('Part 2: null data, %d comparisons: P(report a p<0.05 finding) = %.3f (theory %.3f)' % (K, fwer, 1 - 0.95 ** K))
print('Part 2: with Bonferroni the same rate is %.3f' % fwer_b)
assert fwer > 0.5 and fwer_b < 0.10

# ---- Part 3: no fixed seed / data protocol => seed shopping ----
first05 = first001 = None
for seed in range(1, 20001):
    r = random.Random(seed)
    p = pval(draw(r, N, P0), N, draw(r, N, P0), N)
    if first05 is None and p < 0.05:
        first05 = seed
    if first001 is None and p < 0.001:
        first001 = seed
    if first05 and first001:
        break
print('Part 3: first seed giving p<0.05 on a single null endpoint:', first05)
print('Part 3: first seed giving p<0.001 on a single null endpoint:', first001)
assert first05 is not None and first05 < 200 and first001 is not None

print('RESULT: spec admits a vacuous or gamed submission. No endpoint, comparator, alpha, multiplicity rule, rubric or verifier exists to reject it.')
