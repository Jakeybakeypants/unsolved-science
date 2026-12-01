from fractions import Fraction as F

# x = 1 - r, where r is the two-locus recombination fraction.
scored_x = (F(95, 100), F(90, 100), F(85, 100))
q = (F(1, 2), F(1, 3), F(1, 6))

# In ascending order, c contains the coefficients of a polynomial
# with roots 1 and x**20 for each of the three scored distances.
c = [F(1)]
for root in (F(1),) + tuple(x**20 for x in scored_x):
    updated = [F(0)] * (len(c) + 1)
    for j, value in enumerate(c):
        updated[j] -= root * value
        updated[j + 1] += value
    c = updated

ages = [10 + 20 * j for j in range(len(c))]
mass = sum(v for v in c if v > 0)
assert mass == -sum(v for v in c if v < 0)
weights_a = {t: v / mass for t, v in zip(ages, c) if v > 0}
weights_b = {t: -v / mass for t, v in zip(ages, c) if v < 0}

# Convert surviving ancestry weights to actual replacement fractions.
# A pulse at age t precedes t rounds of recombination.
def pulse_fractions(weights):
    remaining = F(1)
    pulses = {}
    for t in sorted(weights):
        pulses[t] = weights[t] / remaining
        assert 0 < pulses[t] <= 1
        remaining -= weights[t]
    assert remaining == 0 and pulses[max(pulses)] == 1
    return pulses


def joint_law(pulses, x):
    # At each pulse, pure-source haplotypes drawn with proportions q
    # have covariance S = diag(q) - q q^T. All generations retain q.
    # Track the scalar multiplier of S through migration and mating.
    scale = F(0)
    for t in range(max(pulses), 0, -1):
        m = pulses.get(t, F(0))
        scale = x * ((1 - m) * scale + m)
    matrix = tuple(tuple(q[i] * q[j] + scale * ((q[i] if i == j else 0) - q[i] * q[j]) for j in range(3)) for i in range(3))
    assert all(min(row) >= 0 for row in matrix)
    assert tuple(map(sum, matrix)) == q
    assert tuple(map(sum, zip(*matrix))) == q
    return matrix


def max_gap(a, b):
    return max(abs(u - v) for ra, rb in zip(a, b) for u, v in zip(ra, rb))


pa, pb = map(pulse_fractions, (weights_a, weights_b))
for name, pulses in (("A", pa), ("B", pb)):
    print(f"History {name}, (age, replacement fraction): {[(t, round(float(m), 8)) for t, m in sorted(pulses.items())]}")
assert set(pa).isdisjoint(pb)
assert abs(min(pa) - min(pb)) == 20
for x in scored_x:
    gap = max_gap(joint_law(pa, x), joint_law(pb, x))
    assert gap == 0
    print(f"Scored r={float(1-x):.2f}: exact max gap across all nine joint probabilities = {gap}")
x = F(98, 100)
gap = max_gap(joint_law(pa, x), joint_law(pb, x))
assert gap > F(1, 1000)
print(f"Unscored r={float(1-x):.2f}: max joint-probability gap = {float(gap):.8f}")
print("The most recent pulse dates differ by 20 generations despite identical scored population observables.")
