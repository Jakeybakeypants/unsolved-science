from fractions import Fraction
import math

# Minimal faithful model of the stated criteria for PHYS-21024:
# tier1_formal + exact_numeric_verifier, 'exact algebraic/numeric verification with zero approximation'.
# The catalog supplies NO target quantity, NO reference values and NO parameter table,
# so the only thing an exact verifier can check is self-consistency of the submitted payload.

def exact_numeric_verifier(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs

print('=== Test 1: physics-free tautology is accepted as a PHYS-21024 solution ===')
p1 = {'lhs': '1/3+1/6'.split('+')[0], 'rhs': '1/3'}
t1 = {'lhs': str(Fraction(1, 3) + Fraction(1, 6)), 'rhs': '1/2'}
print('payload', t1, '->', exact_numeric_verifier(t1))

print()
print('=== Test 2: contradictory physical models both pass (parameter unidentifiable) ===')
# He droplet radius R = r0 * N**(1/3); N=1000 gives exact cube root 10.
N = 1000
cube_root = 10
assert cube_root ** 3 == N
for r0 in ['111/50', '2']:  # 2.22 Angstrom (literature-like) vs 2.00 Angstrom (arbitrary)
    R = Fraction(r0) * cube_root
    payload = {'lhs': str(Fraction(r0) * cube_root), 'rhs': str(R)}
    print('r0 =', r0, 'A -> R =', float(R), 'A; verifier accepts:', exact_numeric_verifier(payload))
print('Both incompatible radii are "exactly verified"; nothing pins r0, N, or the observable.')

print()
print('=== Test 3: genuine physical observables cannot meet "zero approximation" ===')
# Poisson pickup probability for k=0 dopants at mean pickup lambda=1 is exp(-1): irrational.
exact_partial = sum(Fraction((-1) ** k, math.factorial(k)) for k in range(30))  # rational truncation
float_val = math.exp(-1.0)
diff = abs(float(exact_partial) - float_val)
print('rational Taylor(30 terms) =', float(exact_partial))
print('float exp(-1)             =', float_val)
print('|diff| =', diff)
print('Fraction(float exp(-1)) == Taylor rational ?', Fraction(float_val) == exact_partial)
print('Fraction(float_val) == exp(-1) is impossible: exp(-1) is irrational (Lindemann-Weierstrass).')
# Float accumulation ambiguity: 'exact numeric' without a number type is undefined.
s = 0.0
for _ in range(10):
    s += 0.1
print('float sum of ten 0.1 =', repr(s), '== 1.0 ?', s == 1.0)
print('Fraction sum of ten 1/10 == 1 ?', sum(Fraction(1, 10) for _ in range(10)) == 1)

print()
print('CONCLUSION: the verifier accepts any rational tautology (Test 1) and any self-consistent but')
print('mutually contradictory parameter set (Test 2), while rejecting every real transcendental')
print('observable of droplet pickup/cooling physics (Test 3). Tier/adapter do not fit the problem.')
