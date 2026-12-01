from fractions import Fraction

population_size = 100
baseline_outcomes = (1,) * 50 + (0,) * 50
respondent_outcomes = (1,) * 40 + (0,) * 10
response_flags = (True,) * 50 + (False,) * 50
followup_worlds = {
    'low': respondent_outcomes + (0,) * 50,
    'high': respondent_outcomes + (1,) * 50,
}

records = {
    name: tuple(
        (prior, responded, outcome if responded else None)
        for prior, responded, outcome in zip(
            baseline_outcomes, response_flags, followup, strict=True
        )
    )
    for name, followup in followup_worlds.items()
}
assert records['low'] == records['high']
observed = records['low']
public_baseline = Fraction(sum(baseline_outcomes), population_size)
answered = [outcome for _, responded, outcome in observed if responded]
respondent_mean = Fraction(sum(answered), len(answered))

baseline_proxy_error = abs(public_baseline - respondent_mean)
candidate_proxy_error = abs(respondent_mean - respondent_mean)
assert baseline_proxy_error == Fraction(3, 10)
assert candidate_proxy_error == 0
print(f'Respondent-mean absolute error: baseline {baseline_proxy_error:.2f}, candidate {candidate_proxy_error:.2f}')

truth = {
    name: Fraction(sum(outcomes), population_size)
    for name, outcomes in followup_worlds.items()
}
for name, prevalence in truth.items():
    print(f'{name}: population prevalence {prevalence:.2f}, baseline error {abs(public_baseline - prevalence):.2f}, candidate error {abs(respondent_mean - prevalence):.2f}')
assert abs(respondent_mean - truth['low']) == Fraction(2, 5)
assert abs(public_baseline - truth['low']) == Fraction(1, 10)
assert abs(respondent_mean - truth['low']) > abs(public_baseline - truth['low'])

lower, upper = truth['low'], truth['high']
midpoint = (lower + upper) / 2
minimax_error = (upper - lower) / 2
assert max(abs(midpoint - lower), abs(midpoint - upper)) == minimax_error == Fraction(1, 4)
print(f'Identical observed panels: population prevalence ranges from {lower:.2f} to {upper:.2f}')
print(f'Across the two worlds, every common point estimate has worst-case absolute error of at least {minimax_error:.2f}')
