from fractions import Fraction


def coarse_mean(state):
    return Fraction(sum(state), len(state))


def main():
    # Two equal-area cells, with storage in millimeters at three times.
    reference = [(100, 100), (150, 50), (100, 100)]
    uniform = [(100, 100)] * len(reference)

    # Closed-domain balance with zero external inputs and outputs.
    # Positive internal transfer moves water from the second cell to the first.
    for trajectory in (reference, uniform):
        assert all(min(state) >= 0 for state in trajectory)
        for before, after in zip(trajectory, trajectory[1:]):
            transfer = after[0] - before[0]
            assert -before[0] <= transfer <= before[1]
            assert after == (before[0] + transfer, before[1] - transfer)

    reference_means = [coarse_mean(state) for state in reference]
    uniform_means = [coarse_mean(state) for state in uniform]
    coarse_error = max(abs(a - b) for a, b in zip(reference_means, uniform_means))
    peak_local_error = max(
        abs(actual - predicted)
        for reference_state, uniform_state in zip(reference, uniform)
        for actual, predicted in zip(reference_state, uniform_state)
    )
    reference_change = reference[1][0] - reference[0][0]
    uniform_change = uniform[1][0] - uniform[0][0]
    assert coarse_error == 0
    assert peak_local_error == 50
    assert (reference_change, uniform_change) == (50, 0)
    print(f'Maximum coarse mean error across all times: {coarse_error} mm')
    print(f'Maximum fine-cell storage error: {peak_local_error} mm')
    print(f'First-cell storage change, reference versus uniform: {reference_change} versus {uniform_change} mm')


if __name__ == '__main__':
    main()
