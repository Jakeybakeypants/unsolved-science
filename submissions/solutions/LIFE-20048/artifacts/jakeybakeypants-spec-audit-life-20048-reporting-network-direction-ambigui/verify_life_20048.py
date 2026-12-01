from fractions import Fraction as F
from itertools import product

STATES = tuple(product((0, 1), repeat=3))


def noisy_copy(child, parent):
    return F(9 if child == parent else 1, 10)


def joint(model, forced_a=None):
    result = {}
    for a, b, c in STATES:
        if forced_a is not None and a != forced_a:
            result[a, b, c] = F(0)
            continue
        if model == 'chain':
            pa = F(1, 2) if forced_a is None else F(1)
            pb = noisy_copy(b, a)
        elif model == 'fork':
            pa = noisy_copy(a, b) if forced_a is None else F(1)
            pb = F(1, 2)
        else:
            raise ValueError(model)
        result[a, b, c] = pa * pb * noisy_copy(c, b)
    assert sum(result.values()) == 1
    return result


def p_c1(distribution):
    return sum(p for (a, b, c), p in distribution.items() if c == 1)


def observed_c1(distribution, flag):
    numerator = sum(p for (a, b, c), p in distribution.items() if a == flag and c == 1)
    denominator = sum(p for (a, b, c), p in distribution.items() if a == flag)
    return numerator / denominator


chain = joint('chain')
fork = joint('fork')
tv = sum(abs(chain[state] - fork[state]) for state in STATES) / 2
assert tv == 0 and all(p > 0 for p in chain.values())
print(f'Observational total variation across all eight states: {tv}')
print(f'Both models: P(C=1 | A=0)={observed_c1(chain, 0)}, P(C=1 | A=1)={observed_c1(chain, 1)}')
effects = {}
for model in ('chain', 'fork'):
    low = p_c1(joint(model, forced_a=0))
    high = p_c1(joint(model, forced_a=1))
    effects[model] = high - low
    print(f'{model}: P(C=1 | do(A=0))={low}, P(C=1 | do(A=1))={high}, causal risk difference={high - low}')
assert effects == {'chain': F(16, 25), 'fork': F(0)}
print(f'Identical observational law; intervention predictions differ by {100 * abs(effects["chain"] - effects["fork"]):.0f} percentage points on the risk-difference scale.')
