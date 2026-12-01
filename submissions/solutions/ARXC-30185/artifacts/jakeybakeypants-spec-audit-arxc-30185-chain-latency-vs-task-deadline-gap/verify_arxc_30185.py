from fractions import Fraction

# ARXC-30185 spec audit repro.
# Claim 1: per-task timing checks (execution time <= deadline, the observable the
# paper says is insufficient) pass while the end-to-end data age of a
# sensor->actuation chain is ~10x any individual deadline, and that age changes
# with release offsets even though all (T, C, D) task parameters are identical.
# Claim 2: the criteria define no concrete target, so any trivially true exact
# identity satisfies 'exact numeric verification with zero approximation'.


def data_age_max(T_s, C_s, off_s, T_a, C_a, off_a, horizon=2000):
    """Max data age at the actuation output (integer ms, exact).
    Implicit communication: a consumer job reads, at its release, the newest
    producer output already finished. Age = consumer finish - sensor timestamp."""
    worst = None
    r = off_a
    while r < horizon:
        x = r - off_s - C_s
        if x >= 0:
            k = x // T_s
            ts = off_s + k * T_s
            age = r + C_a - ts
            if worst is None or age > worst:
                worst = age
        r += T_a
    return worst


# Slow sensor/perception stage (T=100) feeding fast control stage (T=10).
T_s, C_s = 100, 1
T_a, C_a = 10, 1
D_s, D_a = T_s, T_a

# Per-task checks (the only thing a task-level verifier looks at)
assert C_s <= D_s and C_a <= D_a
util = Fraction(C_s, T_s) + Fraction(C_a, T_a)
print('per-task checks: C<=D for all tasks, utilization =', util, '(= %.3f)' % float(util))
print('max individual deadline =', max(D_s, D_a), 'ms')

ages = {}
for off_a in range(0, 10):
    ages[off_a] = data_age_max(T_s, C_s, 0, T_a, C_a, off_a)
print('end-to-end max data age vs actuator offset:', ages)

worst = max(ages.values())
best = min(ages.values())
print('worst-case age =', worst, 'ms ; best-case age =', best, 'ms')

chain_req = 50  # any plausible chain-level requirement below the stage period
print('chain requirement', chain_req, 'ms -> violated by', worst - chain_req, 'ms despite all per-task checks passing')
assert worst == 101 and ages[0] == 101
assert ages[1] == 92
assert worst > max(D_s, D_a)          # chain age exceeds EVERY individual deadline
assert worst > 10 * D_a               # >10x the consumer's own deadline
assert worst != best                  # same (T,C,D) tuple -> different chain behaviour
print('=> identical (T,C,D) task sets yield different end-to-end timing (%d vs %d ms):' % (worst, best))
print('   task-level parameters do not identify the chain-level observable.')

# Claim 2: under-specified exact verifier accepts content-free statements
assert Fraction(1, 2) + Fraction(1, 3) == Fraction(5, 6)
assert sum(Fraction(1, 2 ** i) for i in range(1, 30)) + Fraction(1, 2 ** 29) == 1
print('trivial exact identities satisfy the stated criteria; no model, theorem, or target is fixed by the spec.')
print('PROOF COMPLETE')
