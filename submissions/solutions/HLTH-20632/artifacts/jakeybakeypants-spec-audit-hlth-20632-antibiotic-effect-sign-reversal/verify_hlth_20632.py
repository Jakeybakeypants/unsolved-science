from fractions import Fraction as F


def marginals(strata):
    # Each row gives stratum weight, treatment probability, and risks under no treatment and treatment.
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    intervention = [F(0), F(0)]
    for weight, propensity, risk0, risk1 in strata:
        for a, risk in enumerate((risk0, risk1)):
            intervention[a] += weight * risk
            mass = weight * (propensity if a else 1 - propensity)
            joint[a, 1] += mass * risk
            joint[a, 0] += mass * (1 - risk)
    return joint, intervention


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


benefit = [(F(1), F(1, 2), F(9, 20), F(1, 4))]
harm = [(F(1, 2), F(4, 5), F(1, 20), F(3, 20)),
        (F(1, 2), F(1, 5), F(11, 20), F(13, 20))]
joint_b, do_b = marginals(benefit)
joint_h, do_h = marginals(harm)
assert joint_b == joint_h
assert sum(joint_b.values()) == 1
pooled = sum(joint_b[a, 1] for a in (0, 1))
predict = [joint_b[a, 1] / (joint_b[a, 0] + joint_b[a, 1]) for a in (0, 1)]
assert predict == [F(9, 20), F(1, 4)]
baseline = brier(joint_b, [pooled, pooled])
score = brier(joint_b, predict)
assert baseline - score == F(1, 100)
assert score == brier(joint_h, predict)
effect_b = do_b[1] - do_b[0]
effect_h = do_h[1] - do_h[0]
assert effect_b == F(-1, 5) and effect_h == F(1, 10)
print('Exact shared observational table P(treatment, adverse outcome):',
      {key: str(value) for key, value in joint_b.items()})
print(f'Observed risk difference, treated minus untreated: {float(predict[1] - predict[0]):+.2f}')
print(f'Illustrative Brier benchmark, both worlds: {float(baseline):.4f} -> {float(score):.4f}')
print(f'True intervention risk differences: {float(effect_b):+.2f} versus {float(effect_h):+.2f}')
print('The benchmark improvement is identical, but the adverse-outcome-minimizing treatment choice reverses.')
