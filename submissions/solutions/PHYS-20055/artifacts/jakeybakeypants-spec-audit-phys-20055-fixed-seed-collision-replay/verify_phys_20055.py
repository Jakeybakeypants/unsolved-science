from fractions import Fraction
from random import Random


def reference(k):
    # Equal masses, incoming velocities (20*k, 0), restitution 3/5.
    return 4 * k, 16 * k


def baseline(k):
    # Equal masses with restitution 1/2.
    return 5 * k, 15 * k


def loss(predict, cases):
    total = Fraction(0)
    for k in cases:
        prediction = predict(k)
        target = reference(k)
        squared_error = sum((a - b) ** 2 for a, b in zip(prediction, target))
        total += Fraction(squared_error, (20 * k) ** 2)
    return total / len(cases)


def main():
    population = range(1, 1025)
    fixed_suite = Random(20055).sample(population, 16)
    table = {k: reference(k) for k in fixed_suite}
    unseen = [k for k in population if k not in table]

    def replay(k):
        # Return stored labels on the public suite and an elastic collision otherwise.
        return table.get(k, (0, 20 * k))

    baseline_fixed = loss(baseline, fixed_suite)
    replay_fixed = loss(replay, fixed_suite)
    baseline_unseen = loss(baseline, unseen)
    replay_unseen = loss(replay, unseen)
    assert replay_fixed == 0 < baseline_fixed == Fraction(1, 200)
    assert replay_unseen == 16 * baseline_unseen == Fraction(2, 25)
    assert all(sum(replay(k)) == 20 * k for k in population)
    assert all(Fraction(replay(k)[1] - replay(k)[0], 20 * k) == 1 for k in unseen)
    print('Specification-level counterexample; no deployed verifier is invoked.')
    print(f'Fixed suite ({len(fixed_suite)} cases): replay={float(replay_fixed):.6f}, baseline={float(baseline_fixed):.6f}')
    print(f'Unseen inputs from the same grid ({len(unseen)} cases): replay={float(replay_unseen):.6f}, baseline={float(baseline_unseen):.6f}')
    print(f'Unseen loss ratio: {replay_unseen / baseline_unseen}x; replay restitution=1, target restitution=3/5')


if __name__ == '__main__':
    main()
