from collections import Counter


STATES = tuple(range(4))


def trajectory(start, direction):
    return tuple((start + direction * step) % 4 for step in range(5))


def signed_current(path):
    increments = {(state, (state + direction) % 4): direction
                  for state in STATES for direction in (1, -1)}
    return sum(increments[left, right] for left, right in zip(path, path[1:]))


def main():
    expected_counts = Counter({state: 1 for state in STATES})
    for start in STATES:
        forward = trajectory(start, 1)
        reverse = trajectory(start, -1)

        # Each block returns to its start, so the same comparison holds for every block.
        assert forward[0] == reverse[0] == forward[-1] == reverse[-1] == start
        forward_counts = Counter(forward[1:])
        reverse_counts = Counter(reverse[1:])
        assert forward_counts == reverse_counts == expected_counts

        twice_tv = sum(abs(int(state == forward[1]) - int(state == reverse[1]))
                       for state in STATES)
        forward_current = signed_current(forward)
        reverse_current = signed_current(reverse)
        assert twice_tv == 2
        assert (forward_current, reverse_current) == (4, -4)
        print(f'Start {start}: block endpoint {forward[-1]}, occupancy '
              f'{[forward_counts[state] for state in STATES]}, '
              f'one-step TV {twice_tv // 2}, '
              f'signed currents {forward_current:+d} and {reverse_current:+d}, '
              f'absolute current error {abs(forward_current - reverse_current)}')

    print('All four initial states match at every four-step checkpoint and in every '
          'complete block occupancy, by periodicity.')


if __name__ == '__main__':
    main()
