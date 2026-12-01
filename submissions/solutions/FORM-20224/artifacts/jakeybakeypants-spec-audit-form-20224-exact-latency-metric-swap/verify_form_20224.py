from fractions import Fraction

N = 100
DEADLINE_MS = 100
MIN_LATENCY_MS = 1
MIN_ON_TIME = Fraction(99, 100)


def measure(trace):
    assert len(trace) == N
    assert all(type(t) is int and t >= MIN_LATENCY_MS for t in trace)
    total = sum(trace)
    misses = sum(t > DEADLINE_MS for t in trace)
    return total, Fraction(total, N), misses, Fraction(N - misses, N)


steady = measure([99] * N)
mostly_late = measure([1] * 2 + [101] * 98)
assert steady[:2] == mostly_late[:2] == (9900, Fraction(99))
for name, result in [('steady', steady), ('mostly late', mostly_late)]:
    total, mean, misses, on_time = result
    mean_pass = total <= N * DEADLINE_MS
    deadline_pass = on_time >= MIN_ON_TIME
    print(f'{name}: exact mean = {mean} ms; mean certificate passes = {mean_pass}; deadline misses = {misses}/{N}; 99% on-time requirement passes = {deadline_pass}')
    assert mean_pass
assert steady[3] >= MIN_ON_TIME > mostly_late[3]

# Each miss costs at least 100 ms above the 1 ms per-interaction floor.
max_misses = (steady[0] - N * MIN_LATENCY_MS) // (DEADLINE_MS + 1 - MIN_LATENCY_MS)
assert max_misses == mostly_late[2] == 98
print(f'Same exact mean, opposite deadline verdicts; sharp maximum misses at that mean = {max_misses}/{N}.')
