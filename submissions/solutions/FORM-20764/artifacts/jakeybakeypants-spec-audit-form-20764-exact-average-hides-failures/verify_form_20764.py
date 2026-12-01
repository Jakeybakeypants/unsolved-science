from fractions import Fraction

N = 256
BUDGET = 16
SUITE = tuple(range(8))
BLOCKS = tuple(tuple(range(i, i + 8)) for i in range(8, N, 8))
SEEDS = len(BLOCKS)


def hit_counts(schedules):
    assert len(schedules) == SEEDS
    assert all(len(set(q)) == len(q) == BUDGET for q in schedules)
    counts = []
    for hidden in range(N):
        hits = 0
        for queries in schedules:
            # The solver sees objective values only and returns a queried point.
            best = max(queries, key=lambda x: int(x == hidden))
            hits += int(best == hidden)
        counts.append(hits)
    return counts


balanced = hit_counts(tuple(SUITE + block for block in BLOCKS))
fixed = hit_counts((SUITE + BLOCKS[0],) * SEEDS)
assert balanced[:len(SUITE)] == fixed[:len(SUITE)] == [SEEDS] * len(SUITE)
assert Fraction(sum(balanced), N * SEEDS) == Fraction(sum(fixed), N * SEEDS) == Fraction(1, 16)
assert min(balanced) == 1 and min(fixed) == 0
assert fixed.count(0) == 240

print(f'Exact black-box test: {N} objectives, {SEEDS} equally likely seeds, {BUDGET} evaluations per run')
for name, counts in [('balanced search', balanced), ('suite-tuned fixed search', fixed)]:
    suite_rate = Fraction(sum(counts[:len(SUITE)]), len(SUITE) * SEEDS)
    pooled_rate = Fraction(sum(counts), N * SEEDS)
    worst_rate = Fraction(min(counts), SEEDS)
    print(f'{name}: suite success={suite_rate}; full-family mean={pooled_rate}; worst-case success={worst_rate}; zero-success instances={counts.count(0)}')
print('The exact suite scores and exact full-family means tie, but only balanced search satisfies the 1/31 per-instance guarantee.')
