from fractions import Fraction as F
from itertools import product

N = 8
HALF = F(1, 2)


def match(a, b):
    return F(4, 5) if a == b else F(1, 5)


def peer_probability(bits, state):
    p = F(9, 10) if state else F(1, 10)
    k = sum(bits)
    return p**k * (1 - p)**(N - k)


def observational(x, bits, causal):
    total = F(0)
    for state in (0, 1):
        if causal:
            weight = HALF * match(state, x)
        else:
            weight = HALF * match(x, state)
        total += weight * peer_probability(bits, state)
    return total


def intervention(x, bits, causal):
    return sum((match(state, x) if causal else HALF) *
               peer_probability(bits, state) for state in (0, 1))


def main():
    profiles = list(product((0, 1), repeat=N))
    outcomes = [(x, bits) for x in (0, 1) for bits in profiles]
    causal_obs = [observational(x, bits, True) for x, bits in outcomes]
    context_obs = [observational(x, bits, False) for x, bits in outcomes]
    assert sum(causal_obs) == sum(context_obs) == 1
    assert min(causal_obs + context_obs) > 0
    tv = sum(abs(a - b) for a, b in zip(causal_obs, context_obs)) / 2
    assert tv == 0
    print(f'Observational cells: {len(outcomes)} (all positive); exact total variation: {tv}')
    effects = []
    for causal, label in ((True, 'Micro-to-macro influence'), (False, 'Shared context only')):
        means = []
        for x in (0, 1):
            dist = [intervention(x, bits, causal) for bits in profiles]
            assert sum(dist) == 1
            means.append(sum(F(sum(bits), N) * p for bits, p in zip(profiles, dist)))
        effect = means[1] - means[0]
        effects.append(effect)
        print(f'{label}: E[peer prevalence | do(X=0)] = {means[0]}; E[peer prevalence | do(X=1)] = {means[1]}; effect = {effect} ({float(effect):.2%})')
    assert effects == [F(12, 25), F(0)]


if __name__ == '__main__':
    main()
