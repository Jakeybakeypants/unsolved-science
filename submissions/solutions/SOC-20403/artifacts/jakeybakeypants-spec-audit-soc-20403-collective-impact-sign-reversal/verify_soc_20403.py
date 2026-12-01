from fractions import Fraction as F
from math import sqrt

# U is unobserved community readiness, with two equally common levels.
# A is adoption of a campus-community engagement program.
# Y is attainment of a prespecified community outcome at 12 months.
# Each row gives P(A=1 | U), P(Y(0)=1 | U), P(Y(1)=1 | U).
# Generate assignment independently of potential outcomes conditional on U.
benefit = [(F(1, 2), F(5, 16), F(9, 16))] * 2
harm = [(F(1, 4), F(1, 8), F(0)), (F(3, 4), F(7, 8), F(3, 4))]


def summarize(rows):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    ate = F(0)
    for p, q0, q1 in rows:
        for a, pa, qa in ((0, 1 - p, q0), (1, p, q1)):
            joint[a, 1] += pa * qa / 2
            joint[a, 0] += pa * (1 - qa) / 2
        ate += (q1 - q0) / 2
    return joint, ate


j_benefit, ate_benefit = summarize(benefit)
j_harm, ate_harm = summarize(harm)
assert j_benefit == j_harm
assert sum(j_benefit.values()) == 1
assert all(mass > 0 for mass in j_benefit.values())
assert (ate_benefit, ate_harm) == (F(1, 4), F(-1, 8))

# An illustrative observational cohort with exactly the shared cell proportions.
n = 4096
assert all((n * mass).denominator == 1 for mass in j_benefit.values())
counts = {cell: int(n * mass) for cell, mass in j_benefit.items()}
n0 = counts[0, 0] + counts[0, 1]
n1 = counts[1, 0] + counts[1, 1]
r0 = F(counts[0, 1], n0)
r1 = F(counts[1, 1], n1)
gap = r1 - r0
se = sqrt(float(r0 * (1 - r0) / n0 + r1 * (1 - r1) / n1))
lo, hi = float(gap) - 1.96 * se, float(gap) + 1.96 * se
assert gap == ate_benefit and lo > 0 > ate_harm
print('Exact common P(A,Y):', {cell: str(mass) for cell, mass in j_benefit.items()})
print(f'Observational risk difference: {100 * gap:+.1f} percentage points')
print(f'Illustrative 95% Wald interval for the association: [{100 * lo:+.2f}, {100 * hi:+.2f}] percentage points')
print(f'True causal risk difference, benefit world: {100 * ate_benefit:+.1f} percentage points')
print(f'True causal risk difference, harm world: {100 * ate_harm:+.1f} percentage points')
print('Exact equality of the observed laws implies identical likelihoods for every independent observational cohort, including fresh holdouts.')
