from fractions import Fraction
from itertools import product


def exact_errors(n, reverse):
    denominator = 4**n
    rare = Fraction(1, denominator)
    common = Fraction(2**n - 1, denominator)
    return (rare, common) if reverse else (common, rare)


def enumerate_errors(n, reverse):
    errors = []
    for h in (0, 1):
        alphabet = ((h, 0), (h, 1), (2, 0), (2, 1))
        wrong = 0
        for sample in product(alphabet, repeat=n):
            decision = next((symbol for symbol, bit in sample if symbol != 2), None)
            if decision is None:
                decision = int(any(bit for symbol, bit in sample)) ^ reverse
            wrong += decision != h
        errors.append(Fraction(wrong, 4**n))
    return tuple(errors)


for n in range(1, 7):
    for reverse in (False, True):
        assert enumerate_errors(n, reverse) == exact_errors(n, reverse)
print('Exact enumeration agrees with the counting formulas for n=1 through 6.')
print('Each of the 2^n all-erasure transcripts has mass 4^(-n) under both hypotheses.')
print('Every decision incurs one such mass in the sum of errors on each shared transcript.')
for n in (2, 4, 8, 16, 32, 64):
    a = exact_errors(n, False)
    b = exact_errors(n, True)
    bayes_lower_bound = Fraction(1, 2**(n + 1))
    assert sum(a) / 2 == sum(b) / 2 == bayes_lower_bound
    limits = (Fraction(1, 2**n), Fraction(1, 4**n))
    assert all(error <= bound for error, bound in zip(a, limits))
    assert b[0] <= limits[0] and b[1] > limits[1]
    miss_factor = b[1] / limits[1]
    assert miss_factor == 2**n - 1
    print(f'n={n}: both attain exact Bayes risk {bayes_lower_bound}; A meets both error bounds; B misses the H1 bound by a factor of {miss_factor}')
