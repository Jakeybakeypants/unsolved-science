from fractions import Fraction as F

# ASTR-10054 spec audit: stdlib only (fractions), exact arithmetic, no numpy.
# Claim 1: BBH formation-channel mixing fractions are not identifiable from
# population observables when channel distributions are linearly dependent.
# Claim 2: the tier1_formal / exact_numeric_verifier criteria contain no formal
# proposition, so any trivially true exact identity satisfies them.

bins = ['neg', 'zero', 'pos_low', 'pos_high']  # toy chi_eff bins

# Toy per-channel chi_eff distributions (exact rationals)
A = {'neg': F(0), 'zero': F(1, 5), 'pos_low': F(3, 5), 'pos_high': F(1, 5)}          # isolated binary evolution
B = {'neg': F(3, 10), 'zero': F(2, 5), 'pos_low': F(3, 20), 'pos_high': F(3, 20)}    # dynamical / cluster
C = {k: (A[k] + B[k]) / 2 for k in bins}  # third channel that overlaps (e.g. hierarchical / AGN-disk)

for d in (A, B, C):
    assert sum(d.values()) == 1

comps = [A, B, C]

def mix(ws):
    assert sum(ws) == 1 and all(w >= 0 for w in ws)
    return {k: sum(w * c[k] for w, c in zip(ws, comps)) for k in bins}

mixtures = [
    (F(1, 2), F(1, 2), F(0)),
    (F(0), F(0), F(1)),
    (F(1, 4), F(1, 4), F(1, 2)),
    (F(1, 3), F(1, 3), F(1, 3)),
]
obs = [mix(m) for m in mixtures]
print('Distinct channel-fraction vectors giving the observable distribution:')
for m, o in zip(mixtures, obs):
    print('  fractions (A,B,C) =', tuple(str(x) for x in m), '-> pop =', {k: str(v) for k, v in o.items()})
assert all(o == obs[0] for o in obs), 'observables should be identical'

# Exact likelihood of an arbitrary event catalogue is identical, so the Bayes
# factor between any two of these mixtures is exactly 1 for ANY data.
counts = {'neg': 5, 'zero': 20, 'pos_low': 30, 'pos_high': 10}
def likelihood(o):
    p = F(1)
    for k in bins:
        p *= o[k] ** counts[k]
    return p
L = [likelihood(o) for o in obs]
assert all(x == L[0] for x in L)
print('Exact likelihoods equal for all 4 mixtures; Bayes factor = 1 exactly.')
print('Channel fraction is non-identifiable: a 2-parameter simplex family is consistent with the same data.')

# Claim 2: trivial exact identity passes a zero-approximation numeric check
trivial_ok = (F(1, 3) + F(2, 3) == 1) and (F(7, 1) * F(1, 7) == 1)
print('Trivial exact-arithmetic identity accepted as exact verification:', trivial_ok)
print('This is unrelated to BBH formation channels, yet meets: exact numeric verification with zero approximation.')
assert trivial_ok

print('RESULT: spec is loophole-prone: tier1_formal has no formal target, and the astrophysical question is empirical/non-identifiable.')
