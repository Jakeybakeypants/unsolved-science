import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# SOC-20376: 'impact of grand challenges on sustainability and business continuity'.
# Spec: tier3_hybrid_lab + protocol_peer_review, criteria = generic two-stage template.
# Defect 1: tier/domain mismatch (no wet lab exists for a business-economics question,
#           no machine verifier, verifier_repo is 'pending').
# Defect 2: the estimand is undefined: 'sustainability' and 'business continuity' are
#           never operationalised, so two equally 'reproducible analytical screens'
#           of the SAME data give OPPOSITE conclusions (survivorship selection).

spec = {
    'domain': 'Social Sciences',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20376',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}
print('Tier/domain check:', spec['domain'], '->', spec['tier'], '| verifier:', spec['verifier_repo'])
print('Criteria mention a quantity, threshold, estimand, dataset or metric?',
      any(k in spec['criteria'].lower() for k in ('threshold', 'estimand', 'dataset', 'metric', 'effect size', 'tolerance')))


def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


def simulate(n, seed, true_effect=-0.05):
    rng = random.Random(seed)
    rows = []
    for _ in range(n):
        s = 1 if rng.random() < 0.5 else 0          # exposure to a 'grand challenge' shock
        u = rng.gauss(0.0, 1.0)                      # latent firm resilience
        survive = rng.random() < sigmoid(1.0 + 2.0 * u - 1.5 * s)
        profit = u + true_effect * s + rng.gauss(0.0, 0.5)
        rows.append((s, survive, profit))
    return rows


def mean_var(xs):
    m = sum(xs) / len(xs)
    v = sum((x - m) ** 2 for x in xs) / (len(xs) - 1)
    return m, v


def two_sided_p(z):
    return math.erfc(abs(z) / math.sqrt(2.0))


def continuity_metric(rows):
    # Operationalisation A: business continuity = survival rate
    a = [1.0 if sv else 0.0 for s, sv, _ in rows if s == 1]
    b = [1.0 if sv else 0.0 for s, sv, _ in rows if s == 0]
    ma, va = mean_var(a)
    mb, vb = mean_var(b)
    d = ma - mb
    z = d / math.sqrt(va / len(a) + vb / len(b))
    return d, two_sided_p(z)


def sustainability_metric(rows):
    # Operationalisation B: sustainability = profitability of surviving entities
    a = [p for s, sv, p in rows if s == 1 and sv]
    b = [p for s, sv, p in rows if s == 0 and sv]
    ma, va = mean_var(a)
    mb, vb = mean_var(b)
    d = ma - mb
    z = d / math.sqrt(va / len(a) + vb / len(b))
    return d, two_sided_p(z)


rows = simulate(40000, seed=1)
dA, pA = continuity_metric(rows)
dB, pB = sustainability_metric(rows)
print('True causal effect of shock on profitability: -0.05 (harmful)')
print('Metric A (survival-rate difference, exposed - unexposed): %+.4f  p=%.3g' % (dA, pA))
print('Metric B (survivor-only profitability difference):        %+.4f  p=%.3g' % (dB, pB))
assert dA < 0 and pA < 1e-6, 'continuity metric should show significant harm'
assert dB > 0 and pB < 1e-6, 'survivor-only metric should show significant spurious benefit'
print('=> Two spec-compatible readings of "sustainability and business continuity" give opposite, both highly significant, conclusions.')

# Cherry-picking / seed-and-operationalisation shopping with small samples:
# a submitter can pick the (seed, metric) pair that gives the desired sign and significance.
pos_sig = 0
neg_sig = 0
for seed in range(200):
    r = simulate(150, seed=seed)
    try:
        d, p = sustainability_metric(r)
    except (ZeroDivisionError, ValueError):
        continue
    if p < 0.05 and d > 0:
        pos_sig += 1
    if p < 0.05 and d < 0:
        neg_sig += 1
print('Small-sample (n=150) runs of Metric B over 200 seeds: significant positive=%d, significant negative=%d' % (pos_sig, neg_sig))
assert pos_sig > 20, 'a reviewer-free pipeline can always find a seed showing a significant (spurious) benefit'
print('With no fixed estimand, dataset, seed or tolerance in the criteria, any of these can be submitted as passing the "analytical screening" stage.')
print('RESULT: loophole demonstrated (undefined estimand + lab-tier/peer-review mismatch).')
