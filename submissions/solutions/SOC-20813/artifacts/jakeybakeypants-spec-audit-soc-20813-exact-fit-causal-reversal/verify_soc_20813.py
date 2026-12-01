from fractions import Fraction as F


def calculate(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    intervention = [F(0), F(0)]
    assert sum(weight for weight, _, _, _ in strata) == 1
    for weight, propensity, risk0, risk1 in strata:
        assert 0 < propensity < 1
        for a, risk in enumerate((risk0, risk1)):
            p_a = propensity if a else 1 - propensity
            joint[a, 0] += weight * p_a * (1 - risk)
            joint[a, 1] += weight * p_a * risk
            intervention[a] += weight * risk
    return joint, intervention


# A is a capital-requirement tightening; Y is subsequent bank distress.
# Each row gives stratum mass, treatment propensity, and risks under A=0 and A=1.
randomized = [(F(1), F(1, 2), F(2, 5), F(3, 5))]
latent_risk = [
    (F(1, 2), F(1, 10), F(7, 20), F(3, 20)),
    (F(1, 2), F(9, 10), F(17, 20), F(13, 20)),
]
expected = {(0, 0): F(3, 10), (0, 1): F(1, 5),
            (1, 0): F(1, 5), (1, 1): F(3, 10)}
results = []
for name, model in [('randomized', randomized), ('latent risk', latent_risk)]:
    joint, risks = calculate(model)
    error = sum(abs(joint[cell] - expected[cell]) for cell in expected)
    observed = [joint[a, 1] / (joint[a, 0] + joint[a, 1]) for a in (0, 1)]
    assert error == 0
    assert observed == [F(2, 5), F(3, 5)]
    effect = risks[1] - risks[0]
    results.append(effect)
    print(f'{name}: exact joint-table error={error}; observed risk difference={observed[1] - observed[0]}; causal risk difference={effect}')
assert results == [F(1, 5), F(-1, 5)]
print(f'Same complete observable distribution; causal answers differ by {results[0] - results[1]} (40 percentage points).')
