from fractions import Fraction


def main():
    domain_size = 1 << 24
    query_budget = 64
    query_points = tuple(range(query_budget))
    hidden_point = domain_size - 1

    def control_objective(point):
        return int(point == 0)

    def hidden_objective(point):
        return control_objective(point) + 2 * int(point == hidden_point)

    trace = tuple((point, control_objective(point)) for point in query_points)
    reported_point, reported_value = max(trace, key=lambda entry: entry[1])

    def exact_trace_check(objective):
        return (
            all(objective(point) == value for point, value in trace)
            and objective(reported_point) == reported_value
            and reported_value == max(value for _, value in trace)
        )

    control_passes = exact_trace_check(control_objective)
    hidden_passes = exact_trace_check(hidden_objective)
    assert control_passes and hidden_passes
    assert hidden_point not in query_points and hidden_point != 0
    # The objective terms have disjoint support, so the hidden value is a global maximum.
    control_maximum = control_objective(0)
    hidden_maximum = hidden_objective(hidden_point)
    assert reported_value == control_maximum == 1
    assert hidden_maximum == 2
    unseen_points = domain_size - len(query_points)
    print(f'Exact trace check passes on both objectives: {control_passes and hidden_passes}')
    print(f'Exact evaluations: {len(query_points):,} of {domain_size:,}')
    print(f'Reported value: {reported_value}; true maxima: {control_maximum} and {hidden_maximum}')
    print(f'Hidden-instance optimality gap: {hidden_maximum - reported_value}')
    print(f'Hidden-instance achieved fraction of optimum: {Fraction(reported_value, hidden_maximum)}')
    print(f'Unqueried locations that could each hide an improvement: {unseen_points:,}')


if __name__ == '__main__':
    main()
