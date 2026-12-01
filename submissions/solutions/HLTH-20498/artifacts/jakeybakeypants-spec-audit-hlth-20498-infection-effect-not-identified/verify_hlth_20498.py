from fractions import Fraction as F

# X is a recorded infection exposure; Y is subsequent incident RA.
# Each model specifies P(X=1|U), P(Y=1|X=0,U), P(Y=1|X=1,U).
# The two strata of U have equal probability.
causal = [(F(1, 2), F(1, 5), F(2, 5))] * 2
confounded = [(F(1, 5), F(3, 25), F(2, 25)),
              (F(4, 5), F(13, 25), F(12, 25))]


def observed(model):
    table = {}
    for x in (0, 1):
        for y in (0, 1):
            total = F(0)
            for propensity, risk0, risk1 in model:
                exposure = propensity if x else 1 - propensity
                risk = risk1 if x else risk0
                total += exposure * (risk if y else 1 - risk) / 2
            table[x, y] = total
    return table


def effect(model):
    return sum((risk1 - risk0 for _, risk0, risk1 in model), F(0)) / 2


def brier(table, prediction):
    return sum((mass * (prediction[x] - y) ** 2
                for (x, y), mass in table.items()), F(0))


joint_a = observed(causal)
joint_b = observed(confounded)
assert joint_a == joint_b
assert sum(joint_a.values()) == 1
assert all(mass > 0 for mass in joint_a.values())
risk = {x: joint_a[x, 1] / (joint_a[x, 0] + joint_a[x, 1]) for x in (0, 1)}
prevalence = sum(joint_a[x, 1] for x in (0, 1))
constant_score = brier(joint_a, {0: prevalence, 1: prevalence})
exposure_score = brier(joint_a, risk)
assert exposure_score == brier(joint_b, risk) < constant_score
assert (constant_score, exposure_score) == (F(21, 100), F(1, 5))
association = risk[1] - risk[0]
ate_a, ate_b = effect(causal), effect(confounded)
assert association == ate_a == F(1, 5)
assert ate_b == -F(1, 25)
wrong_world_error = abs(association - ate_b)
worst_case_lower_bound = abs(ate_a - ate_b) / 2
assert wrong_world_error == F(6, 25)
assert worst_case_lower_bound == F(3, 25)
print('Identical observed joint cells (00, 01, 10, 11):', ', '.join(str(joint_a[x, y]) for x in (0, 1) for y in (0, 1)))
print(f'Illustrative prevalence baseline Brier: {float(constant_score):.3f}')
print(f'Exposure-only Brier in both worlds: {float(exposure_score):.3f}')
print(f'Observed risk gap: {float(association):+.1%}')
print(f'True interventional risk gaps: {float(ate_a):+.1%} and {float(ate_b):+.1%}')
print(f'Using the observed gap as an effect in world B errs by {100 * float(wrong_world_error):.1f} percentage points')
print(f'Minimum worst-case absolute error from the observed distribution alone: {100 * float(worst_case_lower_bound):.1f} percentage points')