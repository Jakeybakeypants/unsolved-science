from collections import Counter
from fractions import Fraction
from itertools import product


def report(model, stimulus, noise, conscious_state):
    if model == 'state-causes-report':
        return conscious_state
    return stimulus ^ noise


def report_distribution(model, intervention=None):
    counts = Counter()
    for stimulus, noise_bit_a, noise_bit_b in product((0, 1), repeat=3):
        noise = noise_bit_a & noise_bit_b
        natural_state = stimulus ^ noise
        conscious_state = natural_state if intervention is None else intervention
        counts[stimulus, report(model, stimulus, noise, conscious_state)] += 1
    return {cell: Fraction(counts[cell], 8) for cell in product((0, 1), repeat=2)}


def report_effect(model):
    return sum(
        report_distribution(model, 1)[stimulus, 1]
        - report_distribution(model, 0)[stimulus, 1]
        for stimulus in (0, 1)
    )


def main():
    causal = 'state-causes-report'
    parallel = 'parallel-report'
    observed_causal = report_distribution(causal)
    observed_parallel = report_distribution(parallel)
    assert observed_causal == observed_parallel
    assert list(observed_causal.values()) == [Fraction(3, 8), Fraction(1, 8), Fraction(1, 8), Fraction(3, 8)]
    distance = sum(abs(observed_causal[cell] - observed_parallel[cell]) for cell in observed_causal) / 2
    assert distance == 0
    assert report_effect(causal) == 1
    assert report_effect(parallel) == 0
    for (stimulus, response), probability in observed_causal.items():
        print(f'P(stimulus={stimulus}, report={response}) = {probability} under both models')
    print(f'Exact total variation distance between observed distributions: {distance}')
    for model in (causal, parallel):
        print(f'{model}: P(report=1 | do(C=1)) - P(report=1 | do(C=0)) = {report_effect(model)}')


if __name__ == '__main__':
    main()
