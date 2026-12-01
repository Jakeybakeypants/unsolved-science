def capped_successor(x, cap):
    return min(x + 1, cap)


def successor(x):
    return x + 1


def orbit_prefix(step, start, iterations):
    states = [start]
    for _ in range(iterations):
        states.append(step(states[-1]))
    return states


def main():
    largest_start = 31
    iterations = 4096
    cap = largest_start + iterations
    capped = lambda x: capped_successor(x, cap)
    checked_transitions = 0
    for start in range(largest_start + 1):
        capped_prefix = orbit_prefix(capped, start, iterations)
        successor_prefix = orbit_prefix(successor, start, iterations)
        assert capped_prefix == successor_prefix
        checked_transitions += iterations

    # Every start at or above cap maps directly to cap. Every start below
    # cap increments by one until it reaches cap, which is a fixed point.
    assert capped(cap) == cap
    assert orbit_prefix(capped, 0, cap)[-1] == cap
    # For every nonnegative integer x, successor(x) - x is identically 1.
    # Its orbit from x has closed form x + n, so it is unbounded.
    assert successor(cap) - cap == 1
    print(f'Exact matching transitions: {checked_transitions:,}')
    print(f'First differing transition from start {largest_start}: {iterations + 1:,}')
    print(f'At state {cap:,}, capped output = {capped(cap):,}, successor output = {successor(cap):,}')
    print(f'On the nonnegative integers, every capped orbit reaches {cap:,} within {cap:,} steps.')
    print('The successor has no fixed point and every orbit diverges as x + n.')


if __name__ == '__main__':
    main()
