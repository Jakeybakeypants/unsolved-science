from fractions import Fraction


def joint_counts(direction):
    # Three labeled states with exactly one trajectory from each starting state.
    trajectories = [(state, (state + direction) % 3) for state in range(3)]
    return tuple(
        tuple(trajectories.count((start, end)) for end in range(3))
        for start in range(3)
    )


def marginals(joint):
    return tuple(sum(row) for row in joint), tuple(map(sum, zip(*joint)))


reference = joint_counts(1)
submission = joint_counts(-1)
reference_marginals = marginals(reference)
submission_marginals = marginals(submission)
marginal_error = sum(
    abs(Fraction(expected - submitted, 3))
    for reference_counts, submission_counts in zip(reference_marginals, submission_marginals)
    for expected, submitted in zip(reference_counts, submission_counts)
)
transition_error = Fraction(
    sum(reference[start].index(1) != submission[start].index(1) for start in range(3)),
    3,
)
joint_tv = sum(
    Fraction(abs(reference[start][end] - submission[start][end]), 6)
    for start in range(3)
    for end in range(3)
)
assert marginal_error == 0
assert transition_error == joint_tv == 1
print(f'Exact marginal error across both time points: {marginal_error}')
print(f'Wrong next-state predictions: {100 * transition_error}%')
print(f'Total variation between joint transition laws: {joint_tv}')
