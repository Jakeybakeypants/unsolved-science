from fractions import Fraction

# Synthetic four-year outcomes: event-free, invasive event and alive, dead.
# Every death counts as an invasive disease-free survival failure.
counts = {'control': (800, 150, 50), 'olaparib': (860, 70, 70)}
endpoints = {'IDFS failure': (1, 2), 'OS death': (2,)}
control_forecast = {'IDFS failure': Fraction(20, 100), 'OS death': Fraction(5, 100)}
baseline = {arm: control_forecast.copy() for arm in counts}
candidate = {arm: forecasts.copy() for arm, forecasts in baseline.items()}
candidate['olaparib'] = {'IDFS failure': Fraction(14, 100), 'OS death': Fraction(2, 100)}

for forecasts in (baseline, candidate):
    for risks in forecasts.values():
        assert 0 <= risks['OS death'] <= risks['IDFS failure'] <= 1

def brier(forecasts, endpoint, event_indices):
    total = Fraction(0)
    n = 0
    for arm, cells in counts.items():
        p = forecasts[arm][endpoint]
        for index, count in enumerate(cells):
            outcome = int(index in event_indices)
            total += count * (p - outcome) ** 2
            n += count
    return total / n

print('Synthetic data and illustrative baseline; no repository verifier is run.')
print('Same patients, forecasts, horizon, baseline and scoring rule in both comparisons.')
results = {}
for endpoint, indices in endpoints.items():
    rates = {arm: Fraction(sum(cells[i] for i in indices), sum(cells)) for arm, cells in counts.items()}
    delta = rates['olaparib'] - rates['control']
    base = brier(baseline, endpoint, indices)
    cand = brier(candidate, endpoint, indices)
    gain = base - cand
    results[endpoint] = gain
    verdict = 'BEATS BASELINE' if gain > 0 else 'DOES NOT BEAT BASELINE'
    print(f'{endpoint}: observed treatment-minus-control risk {float(delta):+.2%}; baseline Brier {float(base):.5f}; candidate Brier {float(cand):.5f}; baseline minus candidate {float(gain):+.5f}; {verdict}')

assert results['IDFS failure'] == Fraction(180, 100000)
assert results['OS death'] == -Fraction(105, 100000)
print('Verified: changing only the scored endpoint reverses the strict baseline comparison.')