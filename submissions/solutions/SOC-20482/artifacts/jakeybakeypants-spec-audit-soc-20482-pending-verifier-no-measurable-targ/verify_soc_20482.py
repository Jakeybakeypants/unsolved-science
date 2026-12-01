import json
import math
import random

# SOC-20482 spec: tier3_hybrid_lab + protocol_peer_review, criteria = generic two-stage template.
# Demonstrate: (1) the spec defines no measurable acceptance quantity, so ANY submission
# passes a vacuous check; (2) the assistance-dilemma outcome (learning gain vs. help level)
# is not identifiable without a specified learner-prior-knowledge moderator, so opposite
# conclusions are both 'reproducible' under different unspecified choices.

spec = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20482',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: the criteria contain no numeric threshold, effect size, outcome measure, or population.
required_terms = ['effect size', 'cohen', 'threshold', 'p <', 'alpha', 'sample size', 'posttest', 'transfer', 'prior knowledge']
missing = [t for t in required_terms if t not in spec['criteria'].lower()]
print('required quantitative terms missing from criteria: %d/%d' % (len(missing), len(required_terms)))
assert len(missing) == len(required_terms)

# Check 2: a vacuous verifier accepts arbitrary (even contradictory) claims.
def vacuous_verifier(claim):
    return isinstance(claim, dict) and len(claim.get('summary', '')) > 0

claims = [
    {'summary': 'More help is always better'},
    {'summary': 'Less help is always better'},
    {'summary': 'zzz'},
]
print('vacuous verifier accepts contradictory claims:', [vacuous_verifier(c) for c in claims])
assert all(vacuous_verifier(c) for c in claims)

# Check 3: non-identifiability. Simple expertise-reversal model: learning gain as a function
# of help h in [0,1] and learner prior knowledge k in [0,1].
# gain = a*h*(1-k) - b*h^2*k + c*(1-h)*k   (novices benefit from help, experts from struggle)
def gain(h, k, a=1.0, b=0.8, c=0.9):
    return a * h * (1 - k) - b * h * h * k + c * (1 - h) * k

def mean_gain(h, ks):
    return sum(gain(h, k) for k in ks) / len(ks)

random.seed(0)
novice = [random.uniform(0.0, 0.3) for _ in range(2000)]
expert = [random.uniform(0.7, 1.0) for _ in range(2000)]

res = {}
for name, pop in (('novice', novice), ('expert', expert)):
    hs = [i / 100 for i in range(101)]
    best = max(hs, key=lambda h: mean_gain(h, pop))
    res[name] = best
    print('%s population: optimal help level = %.2f, gain(full help)=%.3f, gain(no help)=%.3f' % (
        name, best, mean_gain(1.0, pop), mean_gain(0.0, pop)))

assert mean_gain(1.0, novice) > mean_gain(0.0, novice)
assert mean_gain(0.0, expert) > mean_gain(1.0, expert)
print('Opposite answers to "is it better to give than receive?" both pass a reproducible')
print('in-silico stage because population/prior knowledge is unspecified in the spec.')
print('optimal help gap: %.2f' % abs(res['novice'] - res['expert']))
