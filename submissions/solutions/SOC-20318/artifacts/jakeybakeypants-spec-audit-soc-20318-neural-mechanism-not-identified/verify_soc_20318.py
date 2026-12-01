from fractions import Fraction as F
from itertools import product


def bernoulli(value, probability):
    return probability if value else 1 - probability


# T: randomized treatment, N: neural state, Y: later clinical improvement.
# U: unobserved early response state in the parallel-response model.
p_n = (F(1, 4), F(3, 4))
p_y_given_n = (F(1, 4), F(3, 4))
p_u = (F(1, 3), F(2, 3))
p_n_given_tu = ((F(1, 16), F(5, 8)), (F(3, 8), F(15, 16)))
p_y_given_u = (F(1, 8), F(7, 8))
mediated = {}
parallel = {}
for t, n, y in product(range(2), repeat=3):
    mediated[t, n, y] = F(1, 2) * bernoulli(n, p_n[t]) * bernoulli(y, p_y_given_n[n])
    parallel[t, n, y] = F(1, 2) * sum(
        bernoulli(u, p_u[t]) * bernoulli(n, p_n_given_tu[t][u]) * bernoulli(y, p_y_given_u[u])
        for u in range(2)
    )


def arm_rate(joint, arm, index):
    return 2 * sum(p for cell, p in joint.items() if cell[0] == arm and cell[index] == 1)


def forced_neural_risks_parallel(arm):
    risk = sum(bernoulli(u, p_u[arm]) * p_y_given_u[u] for u in range(2))
    return (risk, risk)


assert sum(mediated.values()) == sum(parallel.values()) == 1
assert mediated == parallel
print('T N Y | mediated joint mass | parallel joint mass')
for cell, mass in mediated.items():
    print(*cell, '|', mass, '|', parallel[cell])
tv = sum(abs(mediated[cell] - parallel[cell]) for cell in mediated) / 2
print('Exact total variation distance:', tv)
for label, joint in (('Mediated', mediated), ('Parallel', parallel)):
    print(label, 'randomized treatment effect on improvement:', arm_rate(joint, 1, 2) - arm_rate(joint, 0, 2))
    print(label, 'randomized treatment effect on neural state:', arm_rate(joint, 1, 1) - arm_rate(joint, 0, 1))
for arm in range(2):
    low, high = forced_neural_risks_parallel(arm)
    mediated_effect = p_y_given_n[1] - p_y_given_n[0]
    parallel_effect = high - low
    assert mediated_effect == F(1, 2) and parallel_effect == 0
    print('Treatment arm', arm, '| risk difference from setting N=1 versus N=0:', 'mediated =', mediated_effect, '| parallel =', parallel_effect)
print('Independent replication of the same treatment design has the same data law in both models at every sample size.')
