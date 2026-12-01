from fractions import Fraction as F

# Synthetic pediatric ICU example, not patient data.
# Each row gives prevalence, HFNC assignment probability, and the
# intubation risks under comparator and HFNC for that severity stratum.
benefit = [(F(1, 2), F(1, 2), F(40, 100), F(20, 100))] * 2
harm = [
    (F(1, 2), F(80, 100), F(4, 100), F(11, 100)),
    (F(1, 2), F(20, 100), F(49, 100), F(56, 100)),
]


def audit(rows):
    p_hfnc = sum(w * p for w, p, r0, r1 in rows)
    p_hfnc_intub = sum(w * p * r1 for w, p, r0, r1 in rows)
    p_ctrl_intub = sum(w * (1 - p) * r0 for w, p, r0, r1 in rows)
    joint = (p_hfnc_intub, p_hfnc - p_hfnc_intub,
             p_ctrl_intub, 1 - p_hfnc - p_ctrl_intub)
    observed_rd = p_hfnc_intub / p_hfnc - p_ctrl_intub / (1 - p_hfnc)
    causal_rd = sum(w * (r1 - r0) for w, p, r0, r1 in rows)
    return joint, observed_rd, causal_rd


a = audit(benefit)
b = audit(harm)
assert a[:2] == b[:2] == ((F(1, 10), F(2, 5), F(1, 5), F(3, 10)), F(-1, 5))
assert a[2] == F(-1, 5) and b[2] == F(7, 100)
print('Identical observed counts per 1000:')
for label, mass in zip(('HFNC and intubated', 'HFNC and not intubated',
                        'Comparator and intubated', 'Comparator and not intubated'), a[0]):
    print(f'  {label}: {1000 * mass}')
for label, result in [('Benefit world', a), ('Harm world', b)]:
    print(f'{label}: observed risk difference {100 * float(result[1]):+.1f} pp; '
          f'causal risk difference {100 * float(result[2]):+.1f} pp')
print('Exact observational equivalence: no test using only treatment and outcome can distinguish these worlds.')
