from fractions import Fraction

N = 1000
# Synthetic potential outcomes for a binary 90-day complication.
# Each row gives event counts under choices 0 and 1, grouped by factual choice.
world_a = ((100, 200), (100, 200))
world_b = ((100, 50), (450, 200))


def make_population(counts):
    return [(a, int(i < counts[a][0]), int(i < counts[a][1]))
            for a in range(2) for i in range(N)]


def observed(population):
    return [(a, (y0, y1)[a]) for a, y0, y1 in population]


def brier(rows, predictions):
    return sum((predictions[a] - y) ** 2 for a, y in rows) / len(rows)


def policy_risk(population, choice):
    return Fraction(sum((y0, y1)[choice] for _, y0, y1 in population), len(population))


pop_a, pop_b = map(make_population, (world_a, world_b))
rows = observed(pop_a)
assert rows == observed(pop_b)

# Register the scores before evaluation; no test-set fitting is required.
baseline = (Fraction(3, 20), Fraction(3, 20))
candidate = (Fraction(1, 10), Fraction(1, 5))
base_loss = brier(rows, baseline)
candidate_loss = brier(rows, candidate)
assert base_loss == Fraction(51, 400)
assert candidate_loss == Fraction(1, 8)
assert candidate_loss < base_loss
choice = min(range(2), key=candidate.__getitem__)
risks_a, risks_b = ([policy_risk(p, c) for c in range(2)] for p in (pop_a, pop_b))
assert risks_a[0] < risks_a[1] and risks_b[1] < risks_b[0]
regret_b = risks_b[choice] - min(risks_b)
assert regret_b == Fraction(3, 20)
print(f'Identical factual records: {len(rows)}')
print(f'Brier loss in either world: baseline={float(base_loss):.4f}, candidate={float(candidate_loss):.4f}, improvement={float(base_loss - candidate_loss):.4f}')
print(f'Candidate selects fixation choice {choice} in both worlds')
for label, risks in (('A', risks_a), ('B', risks_b)):
    print(f'World {label}: intervention risks for choices 0 and 1 = {float(risks[0]):.1%}, {float(risks[1]):.1%}')
print(f'World B: {100 * float(regret_b):.1f} percentage points of excess risk versus the better choice')
