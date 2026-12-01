from fractions import Fraction as F
from math import lgamma, log

# Independent Poisson counts are thinned by preservation and detection.
models = {
    'positive effect': ((40, 60), (F(1, 20), F(2, 15))),
    'negative effect': ((40, 20), (F(1, 20), F(2, 5))),
}
no_glaciation_post = 40
observed_means = []
effects = []
for label, (rates, detection) in models.items():
    means = tuple(rate * p for rate, p in zip(rates, detection))
    effect = rates[1] - no_glaciation_post
    observed_means.append(means)
    effects.append(effect)
    print(f'{label}: true pre/post means={rates}; detection={tuple(map(str, detection))}; observed pre/post means={tuple(map(str, means))}; causal effect={effect:+d} appearances/window')

assert observed_means[0] == observed_means[1] == (F(2), F(8))
assert effects == [20, -20]

def log_likelihood(counts, means):
    return sum(k * log(float(mu)) - float(mu) - lgamma(k + 1) for k, mu in zip(counts, means))

counts = (2, 8)
delta = log_likelihood(counts, observed_means[0]) - log_likelihood(counts, observed_means[1])
assert delta == 0.0
print(f'For observed counts {counts}, log-likelihood difference = {delta:.1f}.')
print('The observed Poisson means are exactly equal, so the likelihood ratio is 1 for every count pair and any number of independent replicates.')
print('An observed fourfold increase is compatible with effects of +20 and -20 appearances per window under the same no-glaciation baseline.')
