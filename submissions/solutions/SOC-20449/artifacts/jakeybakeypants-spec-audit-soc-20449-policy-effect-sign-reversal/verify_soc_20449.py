from fractions import Fraction

# Rates per 1,000 residents. Each group has the same population.
# Each pair lists rates for Black and White residents, respectively.
baseline = (60, 20)
observed_adopter_post = (20, 10)
periods = (-2, -1, 0)


def observed_panel(adopter_post_without_reform):
    rows = {}
    for jurisdiction in ('adopter', 'comparison'):
        for period in periods:
            reform = jurisdiction == 'adopter' and period == 0
            untreated = adopter_post_without_reform if reform else baseline
            observed = observed_adopter_post if reform else untreated
            rows[jurisdiction, period] = (int(reform), observed)
    return rows


def metrics(rates):
    black, white = rates
    return (Fraction(black + white, 2), black - white)


def difference(after, before):
    return tuple(a - b for a, b in zip(after, before))


def change(panel, jurisdiction, start, end):
    return difference(metrics(panel[jurisdiction, end][1]), metrics(panel[jurisdiction, start][1]))


def pair_text(pair):
    return ', '.join(f'{value:+d}' for value in map(int, pair))


worlds = {'benefit': (60, 20), 'harm': (10, 8)}
panels = {name: observed_panel(counterfactual) for name, counterfactual in worlds.items()}
assert panels['benefit'] == panels['harm']
panel = panels['benefit']
pretrend = difference(change(panel, 'adopter', -2, -1), change(panel, 'comparison', -2, -1))
did = difference(change(panel, 'adopter', -1, 0), change(panel, 'comparison', -1, 0))
assert pretrend == (0, 0)
assert did == (-25, -30)
print('Both worlds produce exactly the same observed panel:')
for (jurisdiction, period), (reform, rates) in panel.items():
    print(f'  {jurisdiction} period={period:+d} reform={reform} Black/White rates={rates}')
print('Metric order: pooled incarceration rate, Black-minus-White rate gap.')
print('Observed differential pretrend per 1,000:', pair_text(pretrend))
print('Observed difference-in-differences per 1,000:', pair_text(did))
true_effects = {}
for name, counterfactual in worlds.items():
    true_effects[name] = difference(metrics(observed_adopter_post), metrics(counterfactual))
    print(f'True effect on adopter per 1,000 in {name} world: {pair_text(true_effects[name])}')
assert true_effects['benefit'] == (-25, -30)
assert true_effects['harm'] == (6, 8)
assert all(a < 0 < b for a, b in zip(true_effects['benefit'], true_effects['harm']))
print('PROOF: The same observations and screening estimates are consistent with opposite causal signs for both outcomes.')