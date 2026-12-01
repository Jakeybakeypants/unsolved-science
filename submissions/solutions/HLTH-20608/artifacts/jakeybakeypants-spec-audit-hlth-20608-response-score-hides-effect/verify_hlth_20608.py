from fractions import Fraction as F

# A labels two immunochemotherapy strategies in an HCV-positive
# B-cell lymphoma cohort. Y is a binary oncology response endpoint.
# U is an unmeasured binary prognostic factor with P(U=1)=1/2.
# Rows index A and columns index U. All rates are synthetic.
assignment = ((F(9, 10), F(1, 10)), (F(1, 10), F(9, 10)))
worlds = (
    ((F(35, 100), F(35, 100)), (F(65, 100), F(65, 100))),
    ((F(28, 100), F(98, 100)), (F(2, 100), F(72, 100))),
)


def observed_joint(response):
    return {
        (a, y): sum(
            F(1, 2) * assignment[a][u]
            * (response[a][u] if y else 1 - response[a][u])
            for u in range(2)
        )
        for a in range(2) for y in range(2)
    }


def intervention_risks(response):
    return tuple(sum(response[a]) / 2 for a in range(2))


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


left, right = map(observed_joint, worlds)
assert left == right
assert sum(left.values()) == 1
marginal = sum(mass for (a, y), mass in left.items() if y == 1)
conditional = tuple(left[a, 1] / (left[a, 0] + left[a, 1]) for a in range(2))
base_loss = brier(left, (marginal, marginal))
model_loss = brier(left, conditional)
assert model_loss == brier(right, conditional) < base_loss == brier(right, (marginal, marginal))
assert base_loss - model_loss == F(9, 400)
print('Identical observed P(A,Y) in both worlds:')
for (a, y), mass in sorted(left.items()):
    print(f'  P(A={a}, Y={y}) = {float(mass):.3f}')
print(f'Population Brier in both worlds: prevalence baseline {float(base_loss):.4f}, strategy-conditioned predictor {float(model_loss):.4f}, improvement {float(base_loss - model_loss):.4f}')
effects = []
for i, response in enumerate(worlds, 1):
    r0, r1 = intervention_risks(response)
    effects.append(r1 - r0)
    print(f'World {i}: intervention response risks A=0 {float(r0):.2f}, A=1 {float(r1):.2f}; causal risk difference {float(r1 - r0):+.2f}; better strategy A={int(r1 > r0)}')
assert effects == [F(3, 10), -F(13, 50)]
