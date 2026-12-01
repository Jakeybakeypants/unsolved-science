from fractions import Fraction
from itertools import product

# Synthetic docket: two classes of petitions challenging judicial decisions.
# Each row records the class, case identifier, and whether relief was granted.
N = 100
GRANTS = (20, 60)


def docket(reviewable_counts):
    rows = []
    for case_class, (grants, reviewable) in enumerate(zip(GRANTS, reviewable_counts)):
        assert grants <= reviewable <= N
        for case_id in range(N):
            within_scope = case_id < reviewable
            merits_support_relief = case_id < grants
            rows.append((case_class, case_id, within_scope and merits_support_relief))
    return tuple(rows)


observed = docket(GRANTS)
compatible = set()
for counts in product(*(range(grants, N + 1) for grants in GRANTS)):
    assert docket(counts) == observed
    compatible.add(Fraction(counts[0] - counts[1], N))

# Every grant requires review authority, so each class's scope count
# lies between its grant count and N. The construction attains every count.
lower = Fraction(GRANTS[0] - N, N)
upper = Fraction(N - GRANTS[1], N)
assert min(compatible) == lower and max(compatible) == upper
assert len(compatible) == int((upper - lower) * N) + 1
world_a = (N, GRANTS[1])
world_b = (GRANTS[0], N)
assert docket(world_a) == docket(world_b) == observed
print(f'Identical case-level records in both worlds: {len(observed)} petitions')
print(f'Observed relief rates: A={GRANTS[0] / N:.0%}, B={GRANTS[1] / N:.0%}')
for name, (a, b) in [('World 1', world_a), ('World 2', world_b)]:
    print(f'{name}: legal reviewability A={a / N:.0%}, B={b / N:.0%}, A minus B={100 * (a - b) / N:+.0f} percentage points')
print(f'Sharp bounds on A minus B: [{100 * float(lower):+.0f}, {100 * float(upper):+.0f}] percentage points')
