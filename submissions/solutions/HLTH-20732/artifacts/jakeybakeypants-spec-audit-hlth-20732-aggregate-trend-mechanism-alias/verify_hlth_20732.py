from fractions import Fraction as F
from statistics import mean

# A common population denominator makes counts proportional to rates.
# Each diagnosis cohort contributes lung cancer deaths only in the next year.
incidence = (1000, 900, 800)
stage_mix = (F(1, 2), F(7, 20), F(1, 4))
fixed_mix = (F(1, 2),) * 3
fixed_early = (F(1, 5),) * 3
fixed_late = (F(3, 5),) * 3
changing_early = (F(1, 5), F(7, 50), F(1, 10))
changing_late = (F(3, 5), F(27, 50), F(1, 2))


def death_risks(mix, early, late):
    assert all(0 <= e < l <= 1 and 0 <= p <= 1 for p, e, l in zip(mix, early, late))
    return tuple((1 - p) * e + p * l for p, e, l in zip(mix, early, late))


def expected_deaths(risks):
    return tuple(n * q for n, q in zip(incidence, risks))


q_mix = death_risks(stage_mix, fixed_early, fixed_late)
q_risk = death_risks(fixed_mix, changing_early, changing_late)
assert q_mix == q_risk == (F(2, 5), F(17, 50), F(3, 10))
reference = expected_deaths(q_mix)
assert reference == (400, 306, 240)

# Illustrative endpoint-only score, not the pending adapter's implementation.
# Give the baseline the same incidence and the first cohort's death risk.
baseline = expected_deaths((q_mix[0],) * 3)

def heldout_mae(prediction):
    return mean(abs(prediction[i] - reference[i]) for i in (1, 2))

scores = tuple(heldout_mae(x) for x in (baseline, expected_deaths(q_mix), expected_deaths(q_risk)))
assert scores == (67, 0, 0)

# Hold the final cohort size and stage-specific risks fixed, but reset
# its stage mix to the first cohort's mix in each model.

def deaths_avoided_by_mix(mix, early, late):
    return incidence[-1] * (mix[0] - mix[-1]) * (late[-1] - early[-1])

attribution = (deaths_avoided_by_mix(stage_mix, fixed_early, fixed_late), deaths_avoided_by_mix(fixed_mix, changing_early, changing_late))
assert attribution == (80, 0)

print('Shared diagnosis counts:', incidence)
print('Shared next-year expected deaths:', tuple(map(int, reference)))
print('Held-out mortality MAE in expected deaths: baseline, stage-mix model, within-stage model:', tuple(map(int, scores)))
print('Final-cohort expected deaths avoided by stage-mix change: stage-mix model, within-stage model:', tuple(map(int, attribution)))
