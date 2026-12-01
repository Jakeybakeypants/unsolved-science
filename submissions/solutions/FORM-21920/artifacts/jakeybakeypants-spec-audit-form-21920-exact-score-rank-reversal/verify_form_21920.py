from fractions import Fraction

# Each pair is (candidate pass, baseline pass) on the same task.
strata = {
    'routine': [(1, 1)] * 6 + [(1, 0)] * 3,
    'cross_module': [(0, 1)],
}


def pass_rate(rows, agent):
    return Fraction(sum(row[agent] for row in rows), len(rows))


all_rows = [row for rows in strata.values() for row in rows]
pooled = tuple(pass_rate(all_rows, agent) for agent in range(2))
balanced = tuple(
    sum(pass_rate(rows, agent) for rows in strata.values()) / len(strata)
    for agent in range(2)
)

for name, rows in strata.items():
    print(f'{name}: tasks={len(rows)}, candidate={pass_rate(rows, 0)}, baseline={pass_rate(rows, 1)}')

assert pooled == (Fraction(9, 10), Fraction(7, 10))
assert balanced == (Fraction(1, 2), Fraction(5, 6))
assert pooled[0] - pooled[1] == Fraction(1, 5)
assert balanced[0] - balanced[1] == Fraction(-1, 3)

for name, (candidate, baseline) in [('equal per task', pooled), ('equal per stratum', balanced)]:
    print(f'{name}: candidate={candidate}, baseline={baseline}, delta={candidate - baseline}, improvement={candidate > baseline}')

print('Exact rank reversal on identical paired outcomes; no rounding or reruns.')
