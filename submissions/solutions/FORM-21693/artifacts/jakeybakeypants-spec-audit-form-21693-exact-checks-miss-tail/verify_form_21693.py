def collatz(n):
    return n // 2 if n % 2 == 0 else 3 * n + 1


def fingerprint(step, bound):
    edges = {}
    longest = 0
    for start in range(1, bound + 1):
        n = start
        steps = 0
        while n != 1:
            successor = step(n)
            edges[n] = successor
            n = successor
            steps += 1
            if steps > 10000:
                raise AssertionError(f'Run exceeded step cap at start {start}')
        longest = max(longest, steps)
    return edges, longest


def main():
    bound = 10000
    reference, longest = fingerprint(collatz, bound)
    largest_state = max(max(reference), max(reference.values()))
    trap = 1 << largest_state.bit_length()

    def shadow(n):
        return n if n == trap else collatz(n)

    observed, shadow_longest = fingerprint(shadow, bound)
    assert observed == reference and shadow_longest == longest
    assert trap > largest_state and shadow(trap) == trap > 1
    n = trap
    ordinary_steps = 0
    while n != 1:
        n = collatz(n)
        ordinary_steps += 1
    assert ordinary_steps == trap.bit_length() - 1
    print(f'Identical exact traces for {bound:,} starting values, with {len(reference):,} distinct checked transitions')
    print(f'Largest checked state: {largest_state:,}. Longest checked trajectory: {longest} steps')
    print(f'Outside the checked states, {trap:,} is a fixed point of the shadow map')
    print(f'Ordinary Collatz reaches 1 from that same start in {ordinary_steps} steps')


if __name__ == '__main__':
    main()
