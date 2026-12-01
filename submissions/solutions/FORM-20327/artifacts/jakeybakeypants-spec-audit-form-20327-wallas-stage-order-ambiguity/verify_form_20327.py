from fractions import Fraction


def stage_time_marginals(records):
    return tuple(tuple(sorted(times)) for times in zip(*records))


def canonical_order_rate(records):
    ordered = sum(all(a < b for a, b in zip(row, row[1:])) for row in records)
    return Fraction(ordered, len(records))


stages = ('preparation', 'incubation', 'illumination', 'verification')
n = 4
aligned = tuple(tuple(4 * student + stage for stage in range(4)) for student in range(n))
repaired = tuple(tuple(4 * ((student - stage) % n) + stage for stage in range(4)) for student in range(n))

for records in (aligned, repaired):
    assert len(records) == n
    assert all(len(row) == len(stages) and len(set(row)) == len(stages) for row in records)

marginals = stage_time_marginals(aligned)
assert marginals == stage_time_marginals(repaired)
aligned_rate = canonical_order_rate(aligned)
repaired_rate = canonical_order_rate(repaired)
assert aligned_rate == 1 and repaired_rate == 0

print('Identical exact per-stage timestamp distributions:')
for stage, times in zip(stages, marginals):
    print(f'  {stage}: {times}')
print(f'Canonical-order students in original pairing: {aligned_rate * n}/{n}')
print(f'Canonical-order students after re-pairing: {repaired_rate * n}/{n}')
print(f'Difference: {100 * (aligned_rate - repaired_rate)} percentage points')
