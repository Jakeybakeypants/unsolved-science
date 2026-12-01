from collections import Counter
from fractions import Fraction
from itertools import product


def joint_law(signal_bits):
    counts = Counter()
    for bits in product((-1, 1), repeat=4):
        theta = sum(bits[:signal_bits])
        error = sum(bits[signal_bits:])
        counts[theta + error, theta] += 1
    return {key: Fraction(count, 16) for key, count in counts.items()}


def observation_law(joint):
    marginal = Counter()
    for (y, theta), p in joint.items():
        marginal[y] += p
    return dict(sorted(marginal.items()))


def metrics(joint):
    posterior = {theta: p / observation_law(joint)[0]
                 for (y, theta), p in joint.items() if y == 0}
    mean = sum(theta * p for theta, p in posterior.items())
    variance = sum((theta - mean) ** 2 * p for theta, p in posterior.items())
    conditional_coverage = sum(p for theta, p in posterior.items() if abs(theta) <= 1)
    marginal_coverage = sum(p for (y, theta), p in joint.items() if abs(theta) <= 1)
    return variance, conditional_coverage, marginal_coverage


a, b = joint_law(1), joint_law(2)
assert observation_law(a) == observation_law(b)
assert observation_law(a)[0] == Fraction(3, 8)
assert metrics(a) == (1, 1, 1)
assert metrics(b) == (Fraction(4, 3), Fraction(2, 3), Fraction(1, 2))
print('Common observation law: ' + ', '.join(f'P(Y={y})={p}' for y, p in observation_law(a).items()))
print('Exact population total variation distance: 0')
for name, joint in [('A', a), ('B', b)]:
    var, conditional, marginal = metrics(joint)
    print(f'{name}: Var(theta | Y=0)={var}; [-1,1] coverage given Y=0 is {conditional}, marginal coverage is {marginal}')
