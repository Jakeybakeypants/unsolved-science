def measure(schedule):
    robot_count = 4
    completed = [0] * robot_count
    idle = [0] * robot_count
    longest_idle = 0
    for assignments in schedule:
        assert len(assignments) == len(set(assignments)) == 2
        assert all(0 <= robot < robot_count for robot in assignments)
        for robot in range(robot_count):
            if robot in assignments:
                completed[robot] += 1
                idle[robot] = 0
            else:
                idle[robot] += 1
                longest_idle = max(longest_idle, idle[robot])
    return sum(completed), tuple(completed), longest_idle


def main():
    first_pair = (0, 1)
    second_pair = (2, 3)
    alternating = (first_pair, second_pair) * 4
    batched = (first_pair,) * 4 + (second_pair,) * 4
    alternating_result = measure(alternating)
    batched_result = measure(batched)
    assert alternating_result[:2] == batched_result[:2] == (16, (4, 4, 4, 4))
    assert alternating_result[2] == 1
    assert batched_result[2] == 4
    for name, result in [('alternating', alternating_result), ('batched', batched_result)]:
        total, per_robot, longest_idle = result
        print(f'{name}: completed={total}/16 per_robot={per_robot} max_idle_rounds={longest_idle} service_in_every_two_round_window={longest_idle <= 1}')
    print('Exact completion counts agree while the two-round service property differs.')


if __name__ == '__main__':
    main()
