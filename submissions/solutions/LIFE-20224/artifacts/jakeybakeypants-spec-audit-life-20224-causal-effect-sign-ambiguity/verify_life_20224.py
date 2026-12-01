def observed_counts(rows):
    return tuple(
        (sum(assigned == arm for assigned, _, _ in rows),
         sum((y0, y1)[arm] for assigned, y0, y1 in rows if assigned == arm))
        for arm in (0, 1)
    )


def causal_risk_difference(rows):
    return sum(y1 - y0 for _, y0, y1 in rows) / len(rows)


# Each row contains the observed assignment and both potential outcomes.
# The worlds differ only in outcomes under the unobserved assignment.
world_a = [(0, int(i < 40), 0) for i in range(100)]
world_a += [(1, 1, int(i < 20)) for i in range(100)]
world_b = [(0, int(i < 40), 1) for i in range(100)]
world_b += [(1, 0, int(i < 20)) for i in range(100)]

counts = observed_counts(world_a)
assert counts == observed_counts(world_b) == ((100, 40), (100, 20))
observed_rd = counts[1][1] / counts[1][0] - counts[0][1] / counts[0][0]
effect_a = causal_risk_difference(world_a)
effect_b = causal_risk_difference(world_b)
assert effect_a == -0.60 and effect_b == 0.40
print('Observed adverse events in both worlds: comparator 40/100, strategy 20/100')
print(f'Observed risk difference in both worlds: {100 * observed_rd:+.0f} percentage points')
print(f'True causal risk difference in world A: {100 * effect_a:+.0f} percentage points')
print(f'True causal risk difference in world B: {100 * effect_b:+.0f} percentage points')
print(f'Causal effects differ by {100 * (effect_b - effect_a):.0f} percentage points despite identical observed data')
