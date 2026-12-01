from itertools import combinations


def maximum_independent_set_size(n, edges, delay_after=None):
    best = 0
    steps = 0
    for subset in range(1 << n):
        steps += 1
        size = subset.bit_count()
        if size > best and all(subset & edge != edge for edge in edges):
            best = size
    if delay_after is not None and n > delay_after:
        for _ in range(3 ** n):
            steps += 1
    return best, steps


def main():
    cutoff = 5
    checked = 0
    for n in range(cutoff + 1):
        possible_edges = [(1 << u) | (1 << v) for u, v in combinations(range(n), 2)]
        for graph in range(1 << len(possible_edges)):
            edges = [edge for i, edge in enumerate(possible_edges) if graph & (1 << i)]
            baseline = maximum_independent_set_size(n, edges)
            delayed = maximum_independent_set_size(n, edges, cutoff)
            assert baseline == delayed
            assert baseline[1] == 1 << n
            checked += 1
    assert checked == 1100
    print(f'Identical exact answers and counted iterations on all {checked} labeled graphs with at most {cutoff} vertices.')

    n = 8
    baseline = maximum_independent_set_size(n, [])
    delayed = maximum_independent_set_size(n, [], cutoff)
    assert baseline == (8, 256)
    assert delayed == (8, 6817)
    print(f'At n={n}, both return {n}. Counted iterations diverge from {baseline[1]} to {delayed[1]}.')

    n = 64
    baseline_steps = 1 << n
    delayed_steps = baseline_steps + 3 ** n
    assert delayed_steps > 10 ** 11 * baseline_steps
    print(f'At n={n}, exact loop-count formulas give {baseline_steps} versus {delayed_steps}, a ratio above 100 billion.')
    print('For every n above the cutoff, the iteration ratio is exactly 1 + (3/2)^n. The extra loop writes only to the counter, so every graph answer remains exact.')


if __name__ == '__main__':
    main()
