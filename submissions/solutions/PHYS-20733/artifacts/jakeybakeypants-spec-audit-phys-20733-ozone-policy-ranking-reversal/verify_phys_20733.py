from statistics import mean

POPULATION = 10_000_000
REFERENCE_OZONE = 40
FUTURE_OZONE_WITHOUT_POLICY = 50


def attributable_deaths(ozone_ppb):
    # Toy response: one excess death per 100,000 people per ppb above the reference.
    return (POPULATION // 100_000) * max(0, ozone_ppb - REFERENCE_OZONE)


def absolute_error(predictions, observations):
    return mean(abs(predicted - observed) for predicted, observed in zip(predictions, observations, strict=True))


worlds = {
    'A': {'policy_1': -5, 'policy_2': 5},
    'B': {'policy_1': 5, 'policy_2': -5},
}
historical_ozone = (46, 50, 54)
observations = {name: tuple(attributable_deaths(ozone) for ozone in historical_ozone) for name in worlds}
assert observations['A'] == observations['B']
public_baseline = tuple(attributable_deaths(ozone + 1) for ozone in historical_ozone)
candidate = tuple(attributable_deaths(ozone) for ozone in historical_ozone)
no_policy_deaths = attributable_deaths(FUTURE_OZONE_WITHOUT_POLICY)
candidate_policy = min(worlds['A'], key=worlds['A'].get)
winners = {}
print('Illustrative fixed benchmark: annual attributable deaths')
print(f'Identical historical outcomes: {observations["A"]}')
for name, shifts in worlds.items():
    baseline_mae = absolute_error(public_baseline, observations[name])
    candidate_mae = absolute_error(candidate, observations[name])
    deaths = {policy: attributable_deaths(FUTURE_OZONE_WITHOUT_POLICY + shift) for policy, shift in shifts.items()}
    winners[name] = min(deaths, key=deaths.get)
    policy_change = deaths[candidate_policy] - no_policy_deaths
    regret = deaths[candidate_policy] - deaths[winners[name]]
    assert candidate_mae == 0 < baseline_mae == 100
    assert policy_change == {'A': -500, 'B': 500}[name]
    assert regret == {'A': 0, 'B': 1000}[name]
    print(f'World {name}: baseline MAE={baseline_mae}, candidate MAE={candidate_mae}, best={winners[name]}, candidate={candidate_policy}, deaths versus no policy={policy_change:+d}, regret={regret}')
assert winners['A'] != winners['B']
