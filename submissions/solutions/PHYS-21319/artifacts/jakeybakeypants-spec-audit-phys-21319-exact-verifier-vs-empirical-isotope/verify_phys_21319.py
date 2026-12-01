from fractions import Fraction
import math

# PHYS-21319 spec audit: tier1_formal / exact_numeric_verifier ('zero approximation')
# paired with an EMPIRICAL literature review on solar isotopic compositions.
# Stdlib only (fractions, math). Values are approximate, illustrative literature-scale numbers.

def exact_verifier(claim, reference):
    # Literal reading of the criteria: exact, zero-approximation equality.
    return Fraction(claim) == Fraction(reference)

print('=== A. Vacuous exact claim passes (no solar-physics content) ===')
ne = {'20Ne': '90.48', '21Ne': '0.27', '22Ne': '9.25'}  # terrestrial-like percentages
total = sum(Fraction(v) for v in ne.values())
okA = exact_verifier(total, '100')
print('sum of Ne isotope percentages =', total, '-> exact check passes:', okA)
print('Arithmetic normalisation is exactly verifiable but says nothing about any open question.')
assert okA

print()
print('=== B. Exact equality vs. measurement uncertainty ===')
ref, sigma = Fraction('13.78'), Fraction('0.05')  # solar-wind-scale 20Ne/22Ne +- 1 sigma (illustrative)
candidates = ['13.78', '13.80', '13.75', '13.7800000001']
rej_consistent = 0
for c in candidates:
    within = abs(Fraction(c) - ref) <= sigma
    ok = exact_verifier(c, ref)
    print('claim %-14s within 1 sigma: %-5s exact verifier accepts: %s' % (c, within, ok))
    if within and not ok:
        rej_consistent += 1
print('statistically consistent claims rejected by exact verifier:', rej_consistent)
assert rej_consistent == 3
# Copying the reference value passes trivially: reward hack with zero science
assert exact_verifier(ref, ref)
print('Copying the reference value passes: True (no independent derivation required)')

print()
print('=== C. Non-identifiability of the ratio ===')
r = Fraction('13.78')
pairs = [(r * k, Fraction(k)) for k in range(1, 1001)]
same = sum(1 for a, b in pairs if a / b == r)
print('distinct (n20, n22) abundance pairs giving exactly the same ratio:', same)
assert same == 1000
print('A ratio check cannot identify abundances, source reservoir, or fractionation history.')

print()
print('=== D. Float vs exact representation ambiguity ===')
fl = 0.1 + 0.2
print('float 0.1+0.2 == 0.3 :', fl == 0.3)
print('Fraction(0.1+0.2) == Fraction("0.3") :', Fraction(fl) == Fraction('0.3'))
print('abs diff =', abs(fl - 0.3), '; isclose =', math.isclose(fl, 0.3))
assert fl != 0.3 and Fraction(fl) != Fraction('0.3')
print('Same decimal measurement is accepted or rejected depending on float vs decimal-string encoding.')

print()
print('RESULT: exact/zero-approximation verification is structurally mismatched to an empirical review;')
print('it admits vacuous passes, copy-the-reference passes, and rejects uncertainty-consistent values.')
