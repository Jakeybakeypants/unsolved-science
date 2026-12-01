from fractions import Fraction
from math import sqrt


def observed(site):
    yes, no, missing_yes, missing_no = site
    total = sum(site)
    return tuple(Fraction(n, total) for n in (yes, no, missing_yes + missing_no))


def prevalence(site):
    yes, no, missing_yes, missing_no = site
    return Fraction(yes + missing_yes, sum(site))


worlds = {
    'positive': ((300, 200, 300, 200), (200, 300, 200, 300)),
    'negative': ((300, 200, 100, 400), (200, 300, 400, 100)),
}
positive, negative = worlds.values()
visible = tuple(map(observed, positive))
assert visible == tuple(map(observed, negative))
for name, law in zip(('A', 'B'), visible):
    print(f'Site {name}, both worlds: P(observed yes, observed no, missing) = {tuple(map(str, law))}')

respondent_rates = [yes / (yes + no) for yes, no, _ in visible]
proxy = respondent_rates[0] - respondent_rates[1]
assert proxy == Fraction(1, 5)
p, q = map(float, respondent_rates)
se = sqrt((p * (1 - p) + q * (1 - q)) / 500)
narrow = (float(proxy) - 1.96 * se, float(proxy) + 1.96 * se)
assert narrow[0] > 0
print(f'Respondent-only A minus B: {float(proxy):+.3f}; nominal 95% Wald interval [{narrow[0]:+.3f}, {narrow[1]:+.3f}]')

truths = []
for name, (a, b) in worlds.items():
    contrast = prevalence(a) - prevalence(b)
    truths.append(contrast)
    print(f'{name} world, full-population A minus B: {float(contrast):+.3f}')
assert truths == [Fraction(1, 5), Fraction(-1, 5)]

a, b = visible
lo = a[0] - (b[0] + b[2])
hi = a[0] + a[2] - b[0]
assert (lo, hi) == (Fraction(-2, 5), Fraction(3, 5))
print(f'Sharp population-contrast bounds without nonresponse assumptions: [{float(lo):+.3f}, {float(hi):+.3f}]')
print('Independent repeats under the same protocol have identical observable likelihoods in both worlds at every sample size.')