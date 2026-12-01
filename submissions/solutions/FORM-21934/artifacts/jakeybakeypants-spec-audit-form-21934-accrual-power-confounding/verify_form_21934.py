from fractions import Fraction as F
from math import comb

ALPHA = F(1, 20)
HIGH_POWER = F(4, 5)
LOW_POWER = F(3, 5)
BASE_ALT = F(13, 20)
TRUE_RATE = F(3, 5)


def exact_power(n, p):
    # Upper-tail binomial test of p <= 1/2, randomized at the cutoff.
    # Null weights have denominator 2**n; alternative weights have denominator b**n.
    a, b = p.numerator, p.denominator
    budget = ALPHA * 2**n
    null_tail = alt_tail = 0
    for k in range(n, -1, -1):
        w = comb(n, k)
        v = w * a**k * (b - a)**(n - k)
        if null_tail + w >= budget:
            gamma = (budget - null_tail) / w
            assert 0 <= gamma <= 1
            assert (null_tail + gamma * w) / 2**n == ALPHA
            return (alt_tail + gamma * v) / b**n
        null_tail += w
        alt_tail += v
    raise AssertionError('No rejection boundary found')


def min_sample(p, target):
    return next(n for n in range(1, 201) if exact_power(n, p) >= target)


def response_mass(n, p):
    a, b = p.numerator, p.denominator
    return tuple(F(comb(n, k) * a**k * (b - a)**(n - k), b**n)
                 for k in range(n + 1))


early_n = min_sample(BASE_ALT, HIGH_POWER)
late_n = min_sample(BASE_ALT, LOW_POWER)
assert 1 < late_n < early_n

# Find a rational alternative for which the high-power design first passes at late_n.
lo, hi = BASE_ALT, F(1)
for _ in range(40):
    candidate = (lo + hi) / 2
    if exact_power(late_n, candidate) < HIGH_POWER:
        lo = candidate
    elif exact_power(late_n - 1, candidate) >= HIGH_POWER:
        hi = candidate
    else:
        stronger_alt = candidate
        break
else:
    raise AssertionError('No rational witness found')

plans = {
    'A: stronger assumed response': ((BASE_ALT, HIGH_POWER), (stronger_alt, HIGH_POWER)),
    'B: lower target power': ((BASE_ALT, HIGH_POWER), (BASE_ALT, LOW_POWER)),
}
observables = []
for label, design in plans.items():
    sizes = tuple(min_sample(p, target) for p, target in design)
    assert sizes == (early_n, late_n)
    print(f'{label}: sample sizes {sizes}; exact alpha {ALPHA}')
    for era, n, (p, target) in zip(('early', 'late'), sizes, design):
        below = exact_power(n - 1, p)
        at = exact_power(n, p)
        assert below < target <= at
        print(f'  {era}: planning response {p}; power at n-1 {float(below):.6f}, target {target}, power at n {float(at):.6f}')
    # Planning assumptions need not equal the true response rate.
    # The two trials generate independent outcome counts at TRUE_RATE in both histories.
    observables.append(tuple(response_mass(n, TRUE_RATE) for n in sizes))

(a0, a1), (b0, b1) = observables
assert all(sum(pmf) == 1 for pmf in (a0, a1, b0, b1))
tv = sum(abs(x * y - u * v) for x, u in zip(a0, b0) for y, v in zip(a1, b1)) / 2
assert tv == 0
assert stronger_alt > BASE_ALT
print(f'Enrollment reduction: {early_n - late_n} participants ({float(F(early_n - late_n, early_n)):.1%})')
print(f'Exact total variation between joint response-count laws: {tv}')
print('Same enrollment and outcome law; different planning changes. All checks use exact fractions.')
