from itertools import product


def threshold(value):
    return int(value >= 1)


def parallel_step(state):
    return tuple(threshold(state[i ^ 1]) for i in range(len(state)))


def serial_sweep(state, order):
    current = list(state)
    for i in order:
        current[i] = threshold(current[i ^ 1])
    return tuple(current)


def main():
    n = 12
    states = list(product((0, 1), repeat=n))
    forward = tuple(range(n))
    reverse = forward[::-1]
    parallel_fixed = {s for s in states if parallel_step(s) == s}
    serial_fixed = {s for s in states if serial_sweep(s, forward) == s}
    assert parallel_fixed == serial_fixed
    assert all(parallel_step(parallel_step(s)) == s for s in states)
    periodic = [s for s in states if parallel_step(s) != s]
    serial_converged = sum(serial_sweep(s, forward) in parallel_fixed for s in states)
    assert all(serial_sweep(s, reverse) in parallel_fixed for s in states)
    assert (len(parallel_fixed), len(periodic), serial_converged) == (64, 4032, 4096)
    witness = periodic[0]
    print(f'Identical fixed-point sets: {len(parallel_fixed)} of {len(states)} states')
    print(f'Parallel: {len(periodic)} states on {len(periodic) // 2} period-two cycles')
    print(f'Serial: {serial_converged} of {len(states)} states reach a fixed point in one sweep')
    print(f'Witness: parallel {witness} -> {parallel_step(witness)} -> {witness}')
    print(f'Witness: serial   {witness} -> {serial_sweep(witness, forward)}')
    print('Global convergence: false under parallel updates, true under serial sweeps')


if __name__ == '__main__':
    main()
