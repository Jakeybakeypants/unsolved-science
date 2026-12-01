from fractions import Fraction as F


def bernoulli(p):
    return ((0, 1 - p), (1, p))


def outcomes(model, set_m=None):
    joint = {(m, y): F(0) for m in (0, 1) for y in (0, 1)}
    for u, pu in bernoulli(F(1, 2)):
        for em, pm in bernoulli(F(1, 10)):
            m = u ^ em if set_m is None else set_m
            parent, error = (m, F(9, 50)) if model == 'direct' else (u, F(1, 10))
            for ey, py in bernoulli(error):
                joint[m, parent ^ ey] += pu * pm * py
    return joint


def forecast(joint):
    return {m: joint[m, 1] / (joint[m, 0] + joint[m, 1]) for m in (0, 1)}


def brier(joint, prediction):
    return sum(p * (prediction[m] - y)**2 for (m, y), p in joint.items())


def effect(model):
    return outcomes(model, 1)[1, 1] - outcomes(model, 0)[0, 1]


direct, confounded = (outcomes(model) for model in ('direct', 'confounded'))
assert direct == confounded
baseline = brier(direct, {0: F(1, 2), 1: F(1, 2)})
scores = [brier(direct, forecast(joint)) for joint in (direct, confounded)]
effects = [effect(model) for model in ('direct', 'confounded')]
assert scores == [F(369, 2500)] * 2 and baseline == F(1, 4)
assert effects == [F(16, 25), F(0)]
print('Observational probabilities for (M,Y) = (0,0), (0,1), (1,0), (1,1):')
print('Both models:', ', '.join(str(p) for p in direct.values()))
print(f'Brier loss (lower is better): baseline {baseline:.4f}, direct {scores[0]:.4f}, confounded {scores[1]:.4f}')
print(f'Risk difference under do(M=1) versus do(M=0): direct {effects[0]:.2f}, confounded {effects[1]:.2f}')
print('Any held-out observational sample gives identical scores because the forecasts agree for every input.')
