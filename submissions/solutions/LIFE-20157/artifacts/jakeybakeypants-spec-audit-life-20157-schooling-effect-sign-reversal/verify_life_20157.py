from fractions import Fraction as F


def observed_and_causal(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    causal = F(0)
    for weight, prop, p0, p1 in strata:
        causal += weight * (p1 - p0)
        for a, mass, risk in ((0, 1 - prop, p0), (1, prop, p1)):
            joint[a, 1] += weight * mass * risk
            joint[a, 0] += weight * mass * (1 - risk)
    assert sum(joint.values()) == 1
    return joint, causal


randomized, benefit = observed_and_causal([
    (F(1), F(1, 2), F(8, 25), F(29, 50)),
])
selected, harm = observed_and_causal([
    (F(1, 2), F(4, 5), F(4, 5), F(7, 10)),
    (F(1, 2), F(1, 5), F(1, 5), F(1, 10)),
])
assert randomized == selected
rates = [selected[a, 1] / sum(selected[a, y] for y in (0, 1)) for a in (0, 1)]
observed = rates[1] - rates[0]
assert observed == benefit == F(13, 50)
assert harm == -F(1, 10)
# Under consistency alone, each unobserved counterfactual mean can range from 0 to 1.
lower = selected[1, 1] - selected[0, 1] - sum(selected[1, y] for y in (0, 1))
upper = selected[1, 1] - selected[0, 1] + sum(selected[0, y] for y in (0, 1))
assert (lower, upper) == (F(-37, 100), F(63, 100))
print('Exact shared joint probabilities P(A,Y):', {k: str(v) for k, v in selected.items()})
print(f'Observed success: program {100 * rates[1]:.0f}%, comparator {100 * rates[0]:.0f}%')
print(f'Observed gap: {100 * observed:+.0f} percentage points in both models')
print(f'Causal effect: {100 * benefit:+.0f} points under random assignment, {100 * harm:+.0f} points under selection')
print(f'Causal bounds under consistency alone: [{100 * lower:+.0f}, {100 * upper:+.0f}] percentage points')
