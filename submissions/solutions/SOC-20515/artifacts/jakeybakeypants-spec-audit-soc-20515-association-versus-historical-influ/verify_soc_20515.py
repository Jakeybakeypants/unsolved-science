from fractions import Fraction as F


def observed_and_interventional(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    risk = [F(0), F(0)]
    for weight, p_exposed, p_y0, p_y1 in strata:
        for a, p_a, p_y in ((0, 1 - p_exposed, p_y0), (1, p_exposed, p_y1)):
            joint[a, 0] += weight * p_a * (1 - p_y)
            joint[a, 1] += weight * p_a * p_y
            risk[a] += weight * p_y
    return joint, tuple(risk)


# A is documented prior exposure to Ushinsky; Y is later adoption.
# Each row gives stratum weight, exposure probability, and adoption
# probabilities under no exposure and exposure, respectively.
direct = [(F(1), F(1, 2), F(8, 25), F(17, 25))]
# An unrecorded prior institutional tradition affects both observables.
common_cause = [
    (F(1, 2), F(1, 5), F(1, 5), F(1, 5)),
    (F(1, 2), F(4, 5), F(4, 5), F(4, 5)),
]

j1, r1 = observed_and_interventional(direct)
j2, r2 = observed_and_interventional(common_cause)
assert j1 == j2
association = j1[1, 1] / (j1[1, 0] + j1[1, 1]) - j1[0, 1] / (j1[0, 0] + j1[0, 1])
effect1 = r1[1] - r1[0]
effect2 = r2[1] - r2[0]
assert (association, effect1, effect2) == (F(9, 25), F(9, 25), F(0))
print('Identical observed probability tables, rows A and columns Y:')
for a in (0, 1):
    print(f'A={a}: {float(j1[a, 0]):.2f}, {float(j1[a, 1]):.2f}')
print(f'Observed adoption gap in both models: {100 * float(association):.0f} percentage points')
print(f'Causal adoption gap in the direct-influence model: {100 * float(effect1):.0f} percentage points')
print(f'Causal adoption gap in the shared-tradition model: {100 * float(effect2):.0f} percentage points')