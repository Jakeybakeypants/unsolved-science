import math

# FORM-21087 audit: the title says the problem 'cannot be formalized in mathematics' because it
# depends on (a) current knowledge about X and (b) X being 'naturally defined'. The verification
# block nevertheless demands a Lean/Coq proof or exact numeric check. Any machine verifier can
# only see a concrete formal object (an explicit X, or an extensional test), so it cannot enforce
# (a) or (b). This script shows three consequences.

N = 20000

def sieve(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, int(math.isqrt(n)) + 1):
        if s[i]:
            s[i*i::i] = bytearray(len(s[i*i::i]))
    return s

P = sieve(N)

# 1. 'Naturalness' is intensional, but a numeric verifier is extensional.
#    Same set, one natural definition and one hard-coded gerrymandered table.
natural = {n for n in range(N + 1) if P[n]}
table = frozenset(sorted(natural))          # literal lookup table, 'unnatural' definition
gerrymandered = {n for n in range(N + 1) if n in table}
print('1. natural == gerrymandered on [0,N]:', natural == gerrymandered,
      '| |X| =', len(natural))
print('   -> an exact numeric verifier cannot tell them apart; naturalness is unenforceable.')

# 2. Trivial / vacuous X passes any finite-bound style claim.
#    Claim form: 'X finite => X contained in [0,B]', B = f(7) with f(1)=2, f(2)=4, f(n+1)=f(n)!.
#    f(3)=24, f(4)=24!, f(5)=(24!)! (about 1.4e25 digits), f(6)=f(5)!, f(7)=f(6)!.
log10_f4 = math.log10(math.factorial(24))
digits_f5 = math.lgamma(math.factorial(24) + 1) / math.log(10)
print('2. log10 f(4) = %.2f, log10 f(5) ~ %.3e (so f(7) is astronomically large)'
      % (log10_f4, digits_f5))
for name, X in [('empty set', set()), ('{0}', {0}), ('{n<=20000 : prime}', natural)]:
    ok = (max(X) if X else 0) < 10**100   # far below f(7); 'verified' trivially
    print('   X =', name, '-> bound claim holds trivially:', ok)
print('   -> a formal proof exists for every such X; the criterion is satisfied while the open problem is untouched.')

# 3. 'Current knowledge on X' cannot be encoded: a truncated check is indistinguishable from the open set.
G = [n for n in range(4, N + 1, 2)
     if not any(P[p] and P[n - p] for p in range(2, n // 2 + 1))]
print('3. Goldbach-counterexample set restricted to n<=%d is %s (certified exactly, zero approximation)' % (N, G))
print('   An exact verifier accepts "X = empty set" for the truncation. The unrestricted set')
print('   is open, and nothing in the spec distinguishes the two.')

print('\nConclusion: tier1_formal/exact_numeric_verifier criteria are incompatible with the title\'s own')
print('statement that the problem is not formalizable; the verifier can only certify trivial, gerrymandered, or truncated X.')
