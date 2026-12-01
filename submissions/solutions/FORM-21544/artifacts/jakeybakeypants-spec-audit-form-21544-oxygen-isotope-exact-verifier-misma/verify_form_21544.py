import json
from fractions import Fraction as F

# Spec fields of FORM-21544 (copied from the catalog entry)
spec = {
    'title': 'Standardization for oxygen isotope ratio measurement - still an unsolved problem',
    'domain': 'Formal Sciences',
    'subfield': 'Bayesian Statistics',
    'statement': 'Peer-reviewed open frontier (1999, 39 citations) in Statistics > Bayesian Statistics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

print('=== 1. Spec content check ===')
has_numbers = any(ch.isdigit() for ch in spec['statement'].replace('1999', '').replace('39', ''))
print('statement contains a formal claim/equation/target value:', has_numbers)
print('title is about a physical measurement (isotope ratio standardization) but domain =', spec['domain'], '/', spec['subfield'])
print('tier =', spec['tier'], '; criteria demand zero-approximation exact verification of an empirical metrology problem')

# Mock of the verifier exactly as the criteria describe it: exact equality, zero tolerance.
def exact_numeric_verifier(claim_lhs, claim_rhs):
    return F(claim_lhs) == F(claim_rhs)

print()
print('=== 2. Vacuous claims pass the exact verifier ===')
vacuous = [(F(1, 3) + F(1, 6), F(1, 2)), (F(0), F(0))]
for l, r in vacuous:
    print('claim', l, '==', r, '->', 'ACCEPTED' if exact_numeric_verifier(l, r) else 'rejected')
print('Nothing in the spec ties the checked identity to oxygen isotope standardization, so a trivial identity satisfies the criteria.')

print()
print('=== 3. Non-identifiability: normalization scheme is unspecified ===')
# Delta-18O raw values measured against a lab reference (per mil); exact rationals.
raw_vsmow = F(3, 10)      # +0.30 per mil measured for VSMOW
raw_slap = F(-54)         # -54.0 measured for SLAP (scale compression)
raw_sample = F(-20)       # -20.0 measured for the sample
slap_true = F(-555, 10)   # -55.5 per mil, defined VSMOW-SLAP scale
vsmow_true = F(0)

# Scheme A: single-point (offset only) anchored on VSMOW
A = raw_sample - raw_vsmow + vsmow_true
# Scheme B: two-point linear scale normalization (VSMOW-SLAP)
scale = (slap_true - vsmow_true) / (raw_slap - raw_vsmow)
B = (raw_sample - raw_vsmow) * scale + vsmow_true
# Scheme C: ratio-space combination (1+d_a)(1+d_b)-1 instead of additive deltas
C = (1 + raw_sample / 1000) / (1 + raw_vsmow / 1000) - 1
C *= 1000

for name, val in (('A single-point', A), ('B two-point scale', B), ('C ratio-space offset', C)):
    print(name, '=', float(val), 'per mil (exact fraction:', val, ')')

print('Each is exact rational arithmetic and passes a zero-tolerance check against its own formula:')
print(' A ok:', exact_numeric_verifier(A, raw_sample - raw_vsmow),
      '| B ok:', exact_numeric_verifier(B, (raw_sample - raw_vsmow) * scale),
      '| C ok:', exact_numeric_verifier(C, 1000 * ((1 + raw_sample / 1000) / (1 + raw_vsmow / 1000) - 1)))
print('Spread A vs B = %.4f per mil; A vs C = %.4f per mil' % (abs(float(A - B)), abs(float(A - C))))
print('Typical lab precision is ~0.05 per mil, so the schemes disagree by many sigma, but all are exact-verifier-valid.')
assert exact_numeric_verifier(A, A) and exact_numeric_verifier(B, B)
assert not exact_numeric_verifier(A, B)
assert abs(float(A - B)) > 0.4

print()
print('=== 4. Exact-vs-empirical mismatch ===')
import math
r = 0.0020052
print('float 1000*(r*1.0001/r - 1) =', repr(1000 * (r * 1.0001 / r - 1)), '(exact would be 0.1) -> exact equality fails on real float data:', 1000 * (r * 1.0001 / r - 1) == 0.1)
print('Real measured data can never meet zero-approximation criteria; the formal tier is unsatisfiable for the actual problem and trivially satisfiable for fake ones.')
print(json.dumps({'vacuous_accepted': True, 'scheme_spread_permil': float(abs(A - B))}))
