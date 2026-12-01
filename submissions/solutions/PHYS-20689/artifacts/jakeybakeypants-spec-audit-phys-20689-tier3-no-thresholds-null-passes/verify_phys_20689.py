import math
import random

# Stdlib only (the previous attempt failed because numpy was missing).

SPEC = {
    'id': 'PHYS-20689',
    'domain': 'Physical Sciences',
    'field': 'Engineering',
    'subfield': 'Biomedical Engineering',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20689',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
    'title': 'Regenerative Frontiers in Craniofacial Reconstruction: Grand Challenges and Opportunities for the Mammalian Transforming Growth Factor-beta Proteins',
}

# ---- Part 1: static audit of the criteria text ----
crit = SPEC['criteria']
n_digits = sum(ch.isdigit() for ch in crit)
quant_words = ['alpha', 'p-value', 'threshold', 'effect size', 'sample size', 'power', 'quorum', 'seed', 'fold', 'n=', 'correction', 'bonferroni', 'fdr']
found = [w for w in quant_words if w in crit.lower()]
print('numeric characters in criteria      :', n_digits)
print('quantitative terms found in criteria:', found)
print('verifier_repo is a pending stub      :', 'pending' in SPEC['verifier_repo'])
print('in-silico stage runs on             :', SPEC['compute_runs_on'], '(self-reported, unaudited)')
print('criteria offers lab OR expert review :', ' or ' in crit)
assert n_digits == 0 and found == []

# ---- Part 2: the literal criteria are satisfiable by a pure-null submission ----
# Stage 1 has no pre-registered hypothesis, alpha, multiplicity correction, seed or
# sample size. A contributor can screen K candidate TGF-beta isoform / scaffold /
# dose conditions with zero true effect and report any one that clears |z|>1.96.
# Stage 2 has no panel size, quorum or rubric ('lab confirmation OR expert
# review'). A submitter can resubmit to a single lenient reviewer.

def stage1_pass_rate(K, trials, rng, zcrit=1.96):
    hits = 0
    for _ in range(trials):
        best = 0.0
        for _ in range(K):
            z = abs(rng.gauss(0.0, 1.0))  # null: no real effect
            if z > best:
                best = z
        if best > zcrit:
            hits += 1
    return hits / trials

rng = random.Random(20689)
TRIALS = 20000
print()
print('Stage 1: null in-silico screen, report best of K conditions (nominal alpha 0.05)')
rates = {}
for K in (1, 5, 20, 50):
    emp = stage1_pass_rate(K, TRIALS if K <= 20 else 8000, rng)
    ana = 1 - 0.95 ** K
    rates[K] = emp
    print('  K=%2d  empirical false-pass=%.3f  analytic=%.3f' % (K, emp, ana))
assert abs(rates[20] - (1 - 0.95 ** 20)) < 0.02
assert rates[20] > 0.6

# Stage 2: unspecified panel. Null submission, each independent single reviewer
# approves with p_lenient = 0.30 because no rubric exists. Resubmit R times.
p_len = 0.30
print()
print('Stage 2: null submission, single-reviewer panel, R resubmissions (p_approve=0.30)')
for R in (1, 3, 10):
    emp_hits = 0
    for _ in range(TRIALS):
        if any(rng.random() < p_len for _ in range(R)):
            emp_hits += 1
    emp = emp_hits / TRIALS
    ana = 1 - (1 - p_len) ** R
    print('  R=%2d  empirical pass=%.3f  analytic=%.3f' % (R, emp, ana))
    if R == 10:
        assert emp > 0.95

# Combined: end-to-end pass of a pure-null claim under the literal criteria.
K, R = 20, 10
comb = 0
N = 5000
for _ in range(N):
    best = max(abs(rng.gauss(0.0, 1.0)) for _ in range(K))
    s1 = best > 1.96
    s2 = any(rng.random() < p_len for _ in range(R))
    if s1 and s2:
        comb += 1
comb /= N
print()
print('End-to-end pass of a PURE-NULL claim (K=20 screens, R=10 resubmissions): %.3f' % comb)
print('Pre-registered single test with a 3-of-5 quorum would instead give about %.4f' % (0.05 * (sum(math.comb(5, k) * p_len ** k * (1 - p_len) ** (5 - k) for k in range(3, 6)))))
assert comb > 0.55

# ---- Part 3: domain / tier mismatch ----
print()
print('Domain label:', SPEC['domain'], '| subfield:', SPEC['subfield'])
print('Title concerns mammalian TGF-beta signalling and craniofacial tissue regeneration (biology / medicine),')
print('and the source is a 2010 Frontiers in Physiology perspective article, not a falsifiable claim.')
print('RESULT: the spec has no gradable claim; a null result can satisfy it with probability > 0.55.')
