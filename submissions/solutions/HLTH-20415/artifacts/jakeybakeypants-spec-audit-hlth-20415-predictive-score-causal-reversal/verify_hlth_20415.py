from fractions import Fraction as F

# U is an unobserved prognosis group, equally prevalent in both worlds.
# A is the recorded care strategy; Y is a binary patient-centered endpoint.
# Each row gives the probabilities of Y(0)=1 and Y(1)=1 for one U group.
propensity = (F(1, 4), F(3, 4))
worlds = {
    'benefit': ((F(3, 8), F(5, 8)), (F(3, 8), F(5, 8))),
    'harm': ((F(3, 16), F(1, 16)), (F(15, 16), F(13, 16))),
}

def observed_joint(risks):
    cells = {}
    for a in (0, 1):
        for y in (0, 1):
            cells[a, y] = sum(
                F(1, 2) * (propensity[u] if a else 1 - propensity[u])
                * (risks[u][a] if y else 1 - risks[u][a])
                for u in (0, 1)
            )
    return cells

def brier(cells, forecast):
    return sum(weight * (forecast[a] - y) ** 2 for (a, y), weight in cells.items())

first = observed_joint(worlds['benefit'])
second = observed_joint(worlds['harm'])
assert first == second and sum(first.values()) == 1
forecast = (F(3, 8), F(5, 8))
baseline = (F(1, 2), F(1, 2))
print('Identical joint probabilities for (A,Y):', first)
for name, risks in worlds.items():
    cells = observed_joint(risks)
    assert all(forecast[a] == cells[a, 1] / (cells[a, 0] + cells[a, 1]) for a in (0, 1))
    score = brier(cells, forecast)
    reference = brier(cells, baseline)
    gain = reference - score
    means = tuple(sum(F(1, 2) * row[a] for row in risks) for a in (0, 1))
    effect = means[1] - means[0]
    chosen = int(forecast[1] > forecast[0])
    regret = max(means) - means[chosen]
    assert (score, reference, gain) == (F(15, 64), F(1, 4), F(1, 64))
    assert effect == (F(1, 4) if name == 'benefit' else -F(1, 8))
    assert regret == (0 if name == 'benefit' else F(1, 8))
    print(f'{name}: Brier {score} vs baseline {reference}; improvement {gain}; causal effect {effect}; forecast-implied strategy {chosen}; regret {regret}')
print('The entire observable distribution agrees, so changing evaluation seeds cannot distinguish these worlds using only A and Y.')
