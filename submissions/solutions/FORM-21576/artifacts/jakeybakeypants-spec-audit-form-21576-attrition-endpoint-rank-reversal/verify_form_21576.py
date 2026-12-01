from fractions import Fraction as Q

# Each row gives arm, treatment discontinued, outcome missing, and count.
rows = (
    (0, 1, 1, 5), (0, 1, 0, 35), (0, 0, 1, 5), (0, 0, 0, 55),
    (1, 1, 1, 10), (1, 1, 0, 10), (1, 0, 1, 20), (1, 0, 0, 60),
)
# Frozen arm-level forecasts and an arm-blind baseline for each endpoint.
forecasts = ((Q(2, 5), Q(1, 5)), (Q(1, 10), Q(3, 10)))
baselines = ((Q(3, 10),) * 2, (Q(1, 5),) * 2)
labels = ('treatment discontinuation', 'missing primary outcome')


def rate(arm, endpoint):
    return Q(sum(row[endpoint] * row[3] for row in rows if row[0] == arm),
             sum(row[3] for row in rows if row[0] == arm))


def brier(endpoint, forecast):
    return sum(row[3] * (forecast[row[0]] - row[endpoint]) ** 2 for row in rows) / sum(row[3] for row in rows)


for i, label in enumerate(labels):
    endpoint = i + 1
    control, intervention = (rate(arm, endpoint) for arm in (0, 1))
    baseline = brier(endpoint, baselines[i])
    same = brier(endpoint, forecasts[i])
    other = brier(endpoint, forecasts[1 - i])
    assert intervention - control == (Q(-1, 5) if i == 0 else Q(1, 5))
    assert baseline - same == Q(1, 100)
    assert other - baseline == Q(1, 25)
    print(f'{label}: control={float(control):.0%}, intervention={float(intervention):.0%}, intervention minus control={float(100 * (intervention - control)):+.0f} pp')
    print(f'  Brier loss: baseline={float(baseline):.2f}, same-endpoint forecast={float(same):.2f}, other-endpoint forecast={float(other):.2f}')
print('Changing only the endpoint reverses the arm contrast and which forecast beats baseline.')
