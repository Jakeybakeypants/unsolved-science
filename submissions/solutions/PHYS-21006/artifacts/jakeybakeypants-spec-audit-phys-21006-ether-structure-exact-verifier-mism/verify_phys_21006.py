from fractions import Fraction as F

# Reference data: CODATA neutron-to-electron mass ratio m_n/m_e
REF2018 = F('1838.68366173')
REF2014 = F('1838.68366158')
UNC2018 = F('0.00000089')


def exact_verifier(predict, ref):
    # Mimics criteria: 'exact numeric verification with zero approximation'
    return predict() == ref


print('=== PHYS-21006 spec audit: exact_numeric_verifier vs experimental ether claim ===')

# 1. Tautological 'ether model' with one free parameter passes the exact check.
N = REF2018
model_taut = lambda: N
print('1) Tautological model (m_n/m_e := fitted constant) passes exact check:',
      exact_verifier(model_taut, REF2018))

# 2. Contradictory 'ether structure' models all pass: the structure parameter is unidentifiable.
passes = 0
vals = []
for k in range(1, 1001):
    a = F(k, 7)            # 'ether density ratio' of the electron: arbitrary, 1000 incompatible values
    b = REF2018 / a        # compensating 'ether vortex factor'
    model = (lambda a=a, b=b: a * b)
    if exact_verifier(model, REF2018):
        passes += 1
        vals.append(a)
print('2) Incompatible ether-structure parameter values accepted: %d / 1000' % passes)
print('   range of accepted ether density parameter: %s .. %s' % (float(min(vals)), float(max(vals))))
print('   The only checked observable (mass ratio) is invariant to the structural parameter.')

# 3. Zero tolerance rejects a model that is correct within experimental uncertainty.
diff = abs(REF2014 - REF2018)
model_2014 = lambda: REF2014
ok = exact_verifier(model_2014, REF2018)
print('3) CODATA-2014 value vs CODATA-2018 differ by %s = %.2f sigma(2018)' % (diff, float(diff / UNC2018)))
print('   Exact verifier accepts the 2014-fitted model against the 2018 reference:', ok)
print('   Result depends on which decimal string is chosen, not on physics.')

# 4. The measured value is a decimal string, so any rational fits exactly. Physical meaning is nil.
assert passes == 1000 and not ok
print('CONCLUSION: the tier1_formal/exact_numeric_verifier cannot test an *experimental* ether-structure claim. '
      'It accepts arbitrary contradictory models and rejects within-error ones.')
