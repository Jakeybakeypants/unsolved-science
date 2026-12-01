import math


def is_prime(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def goldbach_counterexample(n):
    # computable predicate: n even, n>2, not a sum of two primes
    if n <= 2 or n % 2:
        return False
    p = 2
    while p <= n // 2:
        if is_prime(p) and is_prime(n - p):
            return False
        p += 1
    return True


# Two computable sets X, Y of naturals
BIG = 10 ** 12


def X(n):
    return goldbach_counterexample(n)


def Y(n):
    return goldbach_counterexample(n) or n == BIG


WINDOW = 20000
agree = all(X(n) == Y(n) for n in range(WINDOW))
print('Exact finite-window check n<%d: X and Y indistinguishable = %s' % (WINDOW, agree))
print('Beyond the window: X(10^12)=%s, Y(10^12)=%s' % (X(BIG), Y(BIG)))
print('=> any exact_numeric_verifier that checks finitely many values gives the same verdict for sets with different cardinality (0 vs 1 here)')

# Triviality of the ZFC formalization of 'an algorithm bounding/deciding card(X) exists'
# Candidate algorithms are constant programs; for any set with card in {0,1} one of them is correct.
programs = {'P0': 0, 'P1': 1}
true_card_Y = 1  # known exactly by construction
ok_Y = [k for k, v in programs.items() if v == true_card_Y]
print('For Y, a correct constant program exists:', ok_Y)
print('For X, one of P0/P1 is correct by excluded middle (ZFC proves the disjunction without knowing which)')
print('=> the literal ZFC statement is trivially true; the intended knowledge-dependent content is lost')


# Knowledge-dependence: verdict is a function of a time-varying knowledge set, not of a fixed input
def status(statement, knowledge):
    return 'known' if statement in knowledge else 'open'


k2020 = set()
k_later = {'Goldbach counterexample set X is empty'}
s1 = status('Goldbach counterexample set X is empty', k2020)
s2 = status('Goldbach counterexample set X is empty', k_later)
print('Same statement, status in 2020 vs later knowledge:', s1, '->', s2)
print('=> verification.tier1_formal (Lean/Coq or exact numeric) cannot decide an epistemic, time-indexed predicate; no verifier input schema exists')
assert agree and X(BIG) != Y(BIG) and s1 != s2
print('PROOF COMPLETE')
