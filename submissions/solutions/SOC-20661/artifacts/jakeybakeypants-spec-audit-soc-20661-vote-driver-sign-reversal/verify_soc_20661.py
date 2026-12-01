from fractions import Fraction as F
from math import log


def vote_model(exposure, vote_unexposed, vote_exposed):
    # U is an unobserved binary stratum with equal population shares.
    # Arguments give probabilities for U=0 and U=1, respectively.
    vote = (vote_unexposed, vote_exposed)
    joint = {}
    for a in (0, 1):
        for y in (0, 1):
            joint[a, y] = sum(
                (exposure[u] if a else 1 - exposure[u])
                * (vote[a][u] if y else 1 - vote[a][u]) / 2
                for u in (0, 1)
            )
    effect = sum(vote_exposed[u] - vote_unexposed[u] for u in (0, 1)) / 2
    return joint, effect


def report(label, joint, effect):
    rates = [joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)]
    accuracy = sum(max(joint[a, 0], joint[a, 1]) for a in (0, 1))
    log_loss = -sum(
        float(joint[a, y]) * log(float(rates[a] if y else 1 - rates[a]))
        for a in (0, 1) for y in (0, 1)
    )
    print(f'{label}: joint cells [00, 01, 10, 11] = {list(joint.values())}')
    print(f'  Vote rates by exposure: {rates}; observed difference: {rates[1] - rates[0]}')
    print(f'  Optimal observational accuracy: {accuracy}; log loss: {log_loss:.6f}')
    print(f'  Average causal effect of exposure: {float(effect):+.1%}')


positive = vote_model((F(1, 2), F(1, 2)), (F(3, 8), F(3, 8)), (F(5, 8), F(5, 8)))
negative = vote_model((F(1, 4), F(3, 4)), (F(3, 16), F(15, 16)), (F(1, 16), F(13, 16)))
assert positive[0] == negative[0] == {(0, 0): F(5, 16), (0, 1): F(3, 16), (1, 0): F(3, 16), (1, 1): F(5, 16)}
assert positive[1] == F(1, 4) and negative[1] == -F(1, 8)
report('Randomized exposure', *positive)
report('Confounded exposure with overlap', *negative)
print('PASS: identical observable distributions, opposite causal signs.')
print('More observations from the same law cannot identify the causal sign.')
