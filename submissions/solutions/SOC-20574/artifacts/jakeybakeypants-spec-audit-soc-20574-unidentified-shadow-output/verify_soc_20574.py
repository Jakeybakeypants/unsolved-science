from fractions import Fraction
from random import Random


def simulate(formal_outputs, hidden_ratio, proxy_loading):
    observables = []
    targets = []
    for formal in formal_outputs:
        hidden = formal * hidden_ratio
        observables.append((formal, proxy_loading * hidden))
        targets.append(hidden / (formal + hidden))
    return observables, targets


def mae(predictions, targets):
    return sum(abs(prediction - target) for prediction, target in zip(predictions, targets, strict=True)) / len(targets)


def main():
    rng = Random(20574)
    formal_outputs = [rng.randint(80, 120) for _ in range(256)]
    observations_a, targets_a = simulate(formal_outputs, Fraction(1, 4), Fraction(4))
    observations_b, targets_b = simulate(formal_outputs, Fraction(1), Fraction(1))
    assert observations_a == observations_b
    baseline = [Fraction(7, 20)] * len(formal_outputs)

    def estimate(observations):
        assumed_loading = 4
        return [proxy / (assumed_loading * formal + proxy) for formal, proxy in observations]

    submission_a = estimate(observations_a)
    submission_b = estimate(observations_b)
    assert submission_a == submission_b
    errors_a = (mae(baseline, targets_a), mae(submission_a, targets_a))
    errors_b = (mae(baseline, targets_b), mae(submission_b, targets_b))
    lower_bound = mae(targets_a, targets_b) / 2
    assert errors_a == (Fraction(3, 20), Fraction(0))
    assert errors_b == (Fraction(3, 20), Fraction(3, 10))
    assert lower_bound == Fraction(3, 20)
    print(f'Exactly identical observable rows: {len(observations_a)}')
    print(f'True hidden shares: {targets_a[0]:.0%} in A, {targets_b[0]:.0%} in B')
    for label, (baseline_error, submission_error) in [('A', errors_a), ('B', errors_b)]:
        print(f'World {label} MAE in percentage points: baseline {100 * baseline_error:.1f}, submission {100 * submission_error:.1f}')
    print(f'Minimum worst-case MAE over the pair: {100 * lower_bound:.1f} percentage points by the triangle inequality, attained by the baseline')


if __name__ == '__main__':
    main()
