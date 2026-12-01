from fractions import Fraction as F

# Each stratum lists its weight, exposure probability, and VTE risks under no exposure and exposure.
worlds = {
    'harmful': [(F(1), F(1, 2), F(20, 1000), F(40, 1000))],
    'protective': [
        (F(1, 2), F(1, 5), F(10, 1000), F(8, 1000)),
        (F(1, 2), F(4, 5), F(60, 1000), F(48, 1000)),
    ],
}

def observed(rows):
    return {
        (a, y): sum(w * (p if a else 1 - p) * (r if y else 1 - r)
                    for w, p, r0, r1 in rows for r in [(r0, r1)[a]])
        for a in (0, 1) for y in (0, 1)
    }

def effect(rows):
    return sum(w * (r1 - r0) for w, _, r0, r1 in rows)

def brier(table, predictions):
    return sum(prob * (predictions[a] - y) ** 2 for (a, y), prob in table.items())

first, second = (observed(rows) for rows in worlds.values())
assert first == second and sum(first.values()) == 1
risks = [first[a, 1] / (first[a, 0] + first[a, 1]) for a in (0, 1)]
prevalence = first[0, 1] + first[1, 1]
baseline = brier(first, [prevalence, prevalence])
for name, rows in worlds.items():
    table = observed(rows)
    score = brier(table, risks)
    assert baseline - score == F(1, 10000)
    print(f'{name}: constant Brier={float(baseline):.6f}, exposure-model Brier={float(score):.6f}, causal risk difference={100 * float(effect(rows)):+.3f} percentage points')
assert effect(worlds['harmful']) == F(20, 1000)
assert effect(worlds['protective']) == -F(7, 1000)
print('Identical exact observed joint probabilities (exposure, VTE):', {key: str(value) for key, value in first.items()})
print('Observed risks: 2% unexposed, 4% exposed; the score improves identically while the causal sign reverses.')
