from collections import defaultdict
from fractions import Fraction
from itertools import product


FLIP_PROBS = (Fraction(1, 10), Fraction(1, 8), Fraction(1, 20))


def distribution(model, stimulus, set_neural=None):
    table = defaultdict(Fraction)
    for u, v, w in product((0, 1), repeat=3):
        weight = Fraction(1)
        for flip, p in zip((u, v, w), FLIP_PROBS):
            weight *= p if flip else 1 - p
        upstream = stimulus ^ u
        neural = upstream if set_neural is None else set_neural
        percept = (neural if model == 'mediator' else upstream) ^ v
        report = percept ^ w
        table[neural, report] += weight
    assert sum(table.values()) == 1
    return dict(table)


def report_rate(model, stimulus, set_neural):
    return sum(weight for (_, report), weight in
               distribution(model, stimulus, set_neural).items() if report == 1)


def main():
    for stimulus in (0, 1):
        a = distribution('mediator', stimulus)
        b = distribution('readout', stimulus)
        assert set(a) == set(b) and len(a) == 4 and min(a.values()) > 0
        tv = sum(abs(a[key] - b[key]) for key in a) / 2
        accuracy = sum(weight for (_, report), weight in a.items()
                       if report == stimulus)
        assert tv == 0 and accuracy == Fraction(77, 100)
        print(f'do(S={stimulus}): full neural/report TV={float(tv):.3f}; '
              f'report accuracy={float(accuracy):.3f}')
        expected = {'mediator': Fraction(27, 40), 'readout': Fraction(0)}
        for model, target in expected.items():
            low = report_rate(model, stimulus, 0)
            high = report_rate(model, stimulus, 1)
            effect = high - low
            assert effect == target
            print(f'  {model}: report rates under do(N=0), do(N=1) '
                  f'= {float(low):.4f}, {float(high):.4f}; '
                  f'causal contrast={float(effect):+.3f}')
    print('Identical stimulus-only evidence leaves a 67.5-point causal gap.')


if __name__ == '__main__':
    main()
