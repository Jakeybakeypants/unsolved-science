from collections import Counter
from fractions import Fraction
from itertools import product


def distribution(model, stimulus, upstream_clamp, neural_clamp):
    observed = Counter()
    experience_one = 0
    report_one = 0
    agreement = 0
    for u, v in product((0, 1), repeat=2):
        weight = (1 if u else 3) * (1 if v else 7)
        p = stimulus ^ u if upstream_clamp is None else upstream_clamp
        n = p if neural_clamp is None else neural_clamp
        e = n if model == 'neural' else p
        r = n ^ v
        observed[stimulus, p, n, r] += weight
        experience_one += weight * e
        report_one += weight * r
        agreement += weight * (e == r)
    assert sum(observed.values()) == 32
    return observed, Fraction(experience_one, 32), Fraction(report_one, 32), Fraction(agreement, 32)


regimes = list(product((0, 1), (None, 0, 1), (None, 0, 1)))
max_tv = max(
    Fraction(sum(abs(a[k] - b[k]) for k in a.keys() | b.keys()), 64)
    for regime in regimes
    for a, b in [(distribution('neural', *regime)[0], distribution('upstream', *regime)[0])]
)
assert max_tv == 0
print(f'Maximum total variation over {len(regimes)} regimes for the full observed joint law: {max_tv}')
for model in ('neural', 'upstream'):
    baseline = distribution(model, 0, None, None)
    low = distribution(model, 0, 0, 0)
    high = distribution(model, 0, 0, 1)
    experience_effect = high[1] - low[1]
    report_effect = high[2] - low[2]
    assert baseline[3] == Fraction(7, 8)
    assert report_effect == Fraction(3, 4)
    assert experience_effect == (1 if model == 'neural' else 0)
    print(f'{model}: baseline report-experience agreement={baseline[3]}, neural clamp effect on report={report_effect}, neural clamp effect on experience={experience_effect}')
