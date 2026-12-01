import math

# Stdlib-only demonstration (no numpy/scipy needed).
# FORM-20352: statements about decidable sets X of naturals that refer to the
# *current knowledge* on X. The catalog tier is tier1_formal / exact_numeric_verifier
# (Lean/Coq proof or exact zero-approximation numeric check).
#
# Part 1: an exact finite-prefix verifier cannot separate two sets that differ only
#         in an open question (finiteness of Fermat primes).
# Part 2: 'current knowledge' is an extra time-indexed parameter that is not part of
#         the formal object X, so the truth value of a knowledge-referring statement
#         flips while X stays fixed. No Lean/Coq proof or numeric check can fix it.

def fermat(n):
    return 2 ** (2 ** n) + 1

def is_fermat_prime(n):
    F = fermat(n)
    if n == 0:
        return True  # F_0 = 3
    # Pepin's test: exact, deterministic, zero approximation.
    return pow(3, (F - 1) // 2, F) == F - 1

N = 12
prefix_A = [n for n in range(N + 1) if is_fermat_prime(n)]

# X_A = {n : 2^(2^n)+1 is prime}. Finiteness of X_A is a famous open problem.
# X_B = {0,1,2,3,4} is trivially finite, with an explicit bound.
X_B = {0, 1, 2, 3, 4}
prefix_B = [n for n in range(N + 1) if n in X_B]

print('Part 1: exact finite-prefix verification (Pepin test, n=0..%d)' % N)
print('  X_A prefix =', prefix_A)
print('  X_B prefix =', prefix_B)
print('  prefixes identical (exact check cannot distinguish):', prefix_A == prefix_B)

def exact_numeric_verifier(claimed_member_list, bound):
    # Models the 'exact numeric verification with zero approximation' criterion:
    # any finite exact check passes the same way for X_A and X_B.
    return all((n in claimed_member_list) == is_fermat_prime(n) for n in range(bound + 1))

ok_A = exact_numeric_verifier(prefix_A, N)
ok_B = exact_numeric_verifier(sorted(X_B), N)
print('  verifier accepts claim X=X_A-prefix:', ok_A, '| accepts claim X=X_B:', ok_B)
assert ok_A and ok_B and prefix_A == prefix_B

# Part 2: knowledge-indexed statement. Model knowledge state K_t as the set of
# indices n whose membership status has been settled by time t (hypothetical
# schedule). The statement S_t = 'knowledge at t settles membership of every n <= 20'
# depends on t, not on X.
def known_upto(t):
    return {1990: 9, 2000: 16, 2010: 19, 2020: 20}[t]  # illustrative schedule

def S(t, m=20):
    return known_upto(t) >= m

print('\nPart 2: truth of a knowledge-referring statement for a FIXED set X_A')
vals = {}
for t in (1990, 2000, 2010, 2020):
    vals[t] = S(t)
    print('  t=%d  S_t=%s  (X_A unchanged: %s)' % (t, vals[t], prefix_A))
assert len(set(vals.values())) == 2
print('  Same formal object X_A, different truth values => the statement is not a')
print('  function of X alone; the formal-proof/exact-numeric tier has no parameter for t.')

# Part 3: any submitted proof of a time-free restatement is vacuous.
# E.g. 'for all X decidable, exists t with K_t(X)' is trivially satisfiable by choosing t.
print('\nConclusion: acceptance is either vacuous (prefix checks pass for both a finite and an')
print('open-status set) or undefined (no fixed knowledge-state parameter). Spec is loopholed.')
