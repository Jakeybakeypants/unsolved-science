from math import isclose, log

# Synthetic counterexample, not a fit to measured LnCl3 data.
# All quantities are molar and evaluated at a fixed pressure.
CP = 100.0
LATENT_HEAT = 25000.0
T_REF = 300.0
PUBLIC = (57, 58, 60, 62, 64, 66, 68, 70, 71)
HOLDOUT = 67


def reference_tm(z):
    return 1050.0 + 3.0 * (z - HOLDOUT)


def phase_state(z, t, liquid, alternative):
    # The alternative changes only the relative phase entropy of the holdout.
    target = reference_tm(z) + 450.0 * (alternative and z == HOLDOUT)
    h = CP * (t - T_REF) + liquid * LATENT_HEAT
    s = CP * log(t / T_REF) + liquid * LATENT_HEAT / target
    return h - t * s, h, CP


def delta_g(z, t, alternative):
    return phase_state(z, t, True, alternative)[0] - phase_state(z, t, False, alternative)[0]


def melting_point(z, alternative):
    lo, hi = 500.0, 2000.0
    assert delta_g(z, lo, alternative) > 0 > delta_g(z, hi, alternative)
    for _ in range(48):
        mid = (lo + hi) / 2.0
        if delta_g(z, mid, alternative) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def public_mae(prediction):
    return sum(abs(prediction(z) - reference_tm(z)) for z in PUBLIC) / len(PUBLIC)


baseline = public_mae(lambda z: reference_tm(z) + 25.0)
scores = [public_mae(lambda z: melting_point(z, alt)) for alt in (False, True)]
assert baseline == 25.0 and all(score < 1e-8 for score in scores)
for z in PUBLIC + (HOLDOUT,):
    for t in (600.0, 1050.0, 1500.0, 1800.0):
        for liquid in (False, True):
            assert phase_state(z, t, liquid, False)[1:] == phase_state(z, t, liquid, True)[1:]

first, second = (melting_point(HOLDOUT, alt) for alt in (False, True))
assert isclose(first, 1050.0) and isclose(second, 1500.0)
assert delta_g(HOLDOUT, 1200.0, False) < 0 < delta_g(HOLDOUT, 1200.0, True)
print(f'Synthetic public MAE: baseline {baseline:.3f} K, model A {scores[0]:.3f} K, model B {scores[1]:.3f} K')
print(f'With identical phase enthalpy and Cp curves, unseen melting points are {first:.3f} K and {second:.3f} K')
print(f'At 1200 K, liquid-minus-solid Gibbs energy is {delta_g(HOLDOUT, 1200.0, False):.3f} versus {delta_g(HOLDOUT, 1200.0, True):.3f} J/mol')
print(f'Any single prediction from the shared observations has at least {abs(second - first) / 2:.3f} K error in one of the two models')
