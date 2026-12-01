from fractions import Fraction
from math import lgamma, log


def observed_means(totals, coverage):
    return tuple(total * share for total, share in zip(totals, coverage))


def log_likelihood(counts, means):
    return sum(k * log(float(mu)) - float(mu) - lgamma(k + 1)
               for k, mu in zip(counts, means))


counts = (100, 60)
scenarios = {
    'decline': ((200, 80), (Fraction(1, 2), Fraction(3, 4))),
    'growth': ((200, 300), (Fraction(1, 2), Fraction(1, 5))),
}
means_by_name = {}
changes = {}
print(f'Synthetic early and late archive counts: {counts}')
print('Transactions have equal real value; the two periods have equal duration.')
print('Independent Poisson transactions with independent archival retention give Poisson archive counts with means equal to true means times coverage.')
for name, (totals, coverage) in scenarios.items():
    means = observed_means(totals, coverage)
    change = Fraction(totals[1], totals[0]) - 1
    means_by_name[name] = means
    changes[name] = change
    print(f'{name}: true mean totals {totals}; coverage {tuple(map(str, coverage))}; archive means {tuple(map(int, means))}; true mean change {float(change):+.0%}')

assert means_by_name['decline'] == means_by_name['growth'] == counts
assert changes == {'decline': Fraction(-3, 5), 'growth': Fraction(1, 2)}
ll_decline = log_likelihood(counts, means_by_name['decline'])
ll_growth = log_likelihood(counts, means_by_name['growth'])
assert ll_decline == ll_growth
print(f'Observed log-likelihoods: {ll_decline:.6f} and {ll_growth:.6f}; likelihood ratio = 1.')
print('Equal Poisson means imply identical joint archive-count distributions for every possible count pair, not just this example.')
recorded_ratio = Fraction(counts[1], counts[0])
assert scenarios['growth'][1][1] / scenarios['growth'][1][0] < recorded_ratio
assert recorded_ratio < scenarios['decline'][1][1] / scenarios['decline'][1][0]
print(f'Given an archive-mean ratio of {recorded_ratio}, the true trend changes sign at a late-to-early coverage ratio of {recorded_ratio}.')
