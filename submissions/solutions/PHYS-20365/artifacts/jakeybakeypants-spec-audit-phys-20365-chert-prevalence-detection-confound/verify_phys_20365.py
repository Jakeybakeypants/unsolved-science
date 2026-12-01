from fractions import Fraction
from math import log, log1p
from random import Random

# Each eligible site has a latent occurrence and one opportunity for detection.
# Assume independent sites and no false positives.
worlds = {
    'rare occurrence, high detection': (Fraction(1, 50), Fraction(4, 5)),
    'common occurrence, low detection': (Fraction(2, 5), Fraction(1, 25)),
}
positive_rates = {prevalence * detection for prevalence, detection in worlds.values()}
assert len(positive_rates) == 1
q = positive_rates.pop()
print(f'Exact positive rate in both worlds: {q} = {float(q):.3f}')
for label, (prevalence, detection) in worlds.items():
    print(f'{label}: prevalence={float(prevalence):.1%}, detection={float(detection):.1%}')
low, high = sorted(prevalence for prevalence, detection in worlds.values())
print(f'True prevalence ratio: {high / low}x')
print('Every ordered one-visit dataset with n visits and k positives has likelihood q^k * (1-q)^(n-k) in both worlds.')
print('Equal-prior best possible world-classification accuracy from these data: 50%')

# Illustrative benchmark, not a claimed implementation of the pending adapter.
# Draw directly from the shared one-visit marginal using exact integer odds.
def positive_count(seed, n):
    rng = Random(seed)
    return sum(rng.randrange(q.denominator) < q.numerator for _ in range(n))


def log_loss(prob, positives, n):
    return -(positives * log(prob) + (n - positives) * log1p(-prob)) / n


n = 100000
train = positive_count(20365, n)
test = positive_count(20366, n)
fit = (train + 1) / (n + 2)
baseline = log_loss(0.05, test, n)
score = log_loss(fit, test, n)
assert score < baseline
print(f'Illustrative held-out log loss: fitted={score:.6f}, reference={baseline:.6f}, improvement={baseline - score:.6f}')
print('The scoring model estimates only the positive rate and cannot distinguish the two worlds.')

# A second conditionally independent visit to the same site adds a new observable.
double_positive = [prevalence * detection ** 2 for prevalence, detection in worlds.values()]
assert double_positive[0] / double_positive[1] == 20
for label, rate in zip(worlds, double_positive):
    recovered_prevalence = q ** 2 / rate
    assert recovered_prevalence == worlds[label][0]
    print(f'{label}: two positive visits per 10000 sites in expectation={float(rate * 10000):.1f}; identified prevalence={float(recovered_prevalence):.1%}')
