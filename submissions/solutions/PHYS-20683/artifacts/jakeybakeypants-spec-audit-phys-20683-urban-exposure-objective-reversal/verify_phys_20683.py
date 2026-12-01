from fractions import Fraction

# Synthetic urban air-quality instance, not data from the cited paper.
# Exposure is an annual mean concentration in micrograms per cubic meter.
populations = (90000, 10000)
baseline = (30, 30)
plans = {'A': (10, 40), 'B': (20, 20)}


def city_mean(exposure):
    return Fraction(sum(n * x for n, x in zip(populations, exposure, strict=True)), sum(populations))


mean_scores = {name: city_mean(values) for name, values in plans.items()}
worst_scores = {name: max(values) for name, values in plans.items()}
mean_winner = min(mean_scores, key=mean_scores.get)
worst_winner = min(worst_scores, key=worst_scores.get)
assert mean_scores == {'A': 13, 'B': 20}
assert worst_scores == {'A': 40, 'B': 20}
assert mean_scores[mean_winner] < mean_scores[worst_winner]
assert worst_scores[worst_winner] < worst_scores[mean_winner]
change = plans[mean_winner][1] - baseline[1]
assert change == 10

for name in plans:
    print(f'Plan {name}: exact population-weighted mean = {mean_scores[name]}, exact worst-neighborhood exposure = {worst_scores[name]}')
print(f'Unique mean minimizer: {mean_winner}; unique worst-neighborhood minimizer: {worst_winner}')
print(f'The mean-optimal plan raises exposure by {change} for {populations[1]} residents relative to baseline.')
print('The rankings reverse on the same feasible set with zero numerical approximation.')
