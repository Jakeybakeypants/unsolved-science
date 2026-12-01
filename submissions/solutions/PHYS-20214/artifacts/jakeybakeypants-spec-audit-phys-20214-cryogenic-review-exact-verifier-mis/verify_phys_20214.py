from fractions import Fraction
import math

# PHYS-20214 audit: a literature-review topic (cryogenic propellant systems) is paired with
# tier1_formal + exact_numeric_verifier + 'zero approximation'. No target quantity, inputs,
# threshold or schema are defined. This script shows three concrete consequences.

def exact_boiloff(k, A, dT, L, hfg):
    # steady conduction heat leak Q = k*A*dT/L, boil-off mass rate = Q/hfg (exact rationals)
    return (k * A * dT / L) / hfg

def toy_exact_verifier(payload):
    # The only thing an 'exact numeric, zero approximation' check can do with an undefined
    # target: recompute the submitter's own formula from the submitter's own inputs.
    inp = {key: Fraction(v) for key, v in payload['inputs'].items()}
    return Fraction(payload['claimed']) == exact_boiloff(**inp)

print('=== 1. Any self-consistent arithmetic passes; verdicts are unconstrained ===')
base = dict(k='1/1000', A='50', dT='200', hfg='446000')
sub_A = dict(base, L='1/10')      # thick insulation
sub_B = dict(base, L='1/1000')    # absurdly thin insulation
claimA = exact_boiloff(**{a: Fraction(b) for a, b in sub_A.items()})
claimB = exact_boiloff(**{a: Fraction(b) for a, b in sub_B.items()})
pA = {'inputs': sub_A, 'claimed': str(claimA), 'conclusion': 'boil-off gap CLOSED'}
pB = {'inputs': sub_B, 'claimed': str(claimB), 'conclusion': 'boil-off gap NOT closed'}
okA, okB = toy_exact_verifier(pA), toy_exact_verifier(pB)
print('submission A accepted:', okA, '| rate kg/s =', float(claimA))
print('submission B accepted:', okB, '| rate kg/s =', float(claimB))
print('rate ratio B/A =', float(claimB / claimA), '(opposite conclusions, both exact-verified)')
# Fully vacuous payload also passes (k*A*dT/L/hfg = 4 with these inputs)
triv = {'inputs': dict(k='4', A='1', dT='1', L='1', hfg='1'), 'claimed': '4'}
okT = toy_exact_verifier(triv)
print('vacuous 4 = 4 payload accepted:', okT)

print()
print('=== 2. Zero-approximation float check is order/representation dependent ===')
leaks = [0.1, 0.2, 0.3]  # W, three heat-leak paths
s1 = (leaks[0] + leaks[1]) + leaks[2]
s2 = leaks[0] + (leaks[1] + leaks[2])
print('(0.1+0.2)+0.3 =', repr(s1), '| 0.1+(0.2+0.3) =', repr(s2), '| equal:', s1 == s2)
print('math.fsum =', repr(math.fsum(leaks)))
print('Fraction(0.1) == Fraction(1,10):', Fraction(0.1) == Fraction(1, 10))
print('Fraction(0.1) - 1/10 =', Fraction(0.1) - Fraction(1, 10))

print()
print('=== 3. Transcendental physics (Tsiolkovsky) has no exact rational output ===')
ve = Fraction(4400)
m0, mf = Fraction(3), Fraction(1)
dv_float = float(ve) * math.log(float(m0 / mf))
r = Fraction(dv_float)
next_float = math.nextafter(dv_float, math.inf)
print('dv = ve*ln(3) =', repr(dv_float), 'm/s; ln(3) is irrational so any rational claim is approximate')
print('adjacent representable claims differ by', next_float - dv_float, 'm/s; true value lies strictly between candidates')
print('Exact rational equals true dv? impossible (ln 3 irrational); zero-approximation undefined')

assert okA and okB and okT
assert s1 != s2
assert Fraction(0.1) != Fraction(1, 10)
assert claimB / claimA == 100
print()
print('PROOF: verifier criteria accept contradictory/vacuous claims and are ill-posed for physical quantities.')
