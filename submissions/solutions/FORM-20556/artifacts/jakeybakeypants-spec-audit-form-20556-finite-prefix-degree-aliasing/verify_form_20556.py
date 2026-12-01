from itertools import chain


# K is the halting set on blank input for an effective enumeration of
# Turing machines with machine 0 defined to halt immediately.
# B is the set of even integers. A_equal is B, and A_hard is B union
# {2 * (cut + i) + 1 : i in K}. Only exactly known bits are evaluated.


def b_bit(n):
    return int(n % 2 == 0)


def hard_bit(n, cut):
    if n % 2 == 0:
        return 1
    i = n // 2 - cut
    if i < 0:
        return 0
    if i == 0:
        return 1
    raise ValueError('This halting bit is not needed for the certificate')


def check(prefix_size):
    sparse_probes = (10**12 + prefix_size, 10**18 + prefix_size + 1)
    cut = max(prefix_size - 1, *sparse_probes) // 2 + 1
    errors_equal = 0
    errors_hard = 0
    for n in chain(range(prefix_size), sparse_probes):
        oracle_answer = b_bit(n)
        errors_equal += int(b_bit(n) != oracle_answer)
        errors_hard += int(hard_bit(n, cut) != oracle_answer)
    first_mismatch = 2 * cut + 1
    good = b_bit(first_mismatch)
    bad = hard_bit(first_mismatch, cut)
    assert errors_equal == errors_hard == 0
    assert (good, bad) == (0, 1)
    print(f'{prefix_size + len(sparse_probes):,} exact checks: errors for A_equal={errors_equal}, A_hard={errors_hard}; first disagreement at n={first_mismatch}, with bits {good} and {bad}')


for size in (100, 10_000, 100_000):
    check(size)
print('Degree proof: A_equal is computable. A_hard is computable from K, and its bit at 2 * (cut + i) + 1 decides K(i).')
print('Thus A_equal is Turing reducible to B, but A_hard is not, despite identical exact check results.')
