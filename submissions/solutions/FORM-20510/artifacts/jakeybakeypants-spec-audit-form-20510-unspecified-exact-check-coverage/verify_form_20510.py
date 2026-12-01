def grundy_values(moves, limit):
    values = [0]
    for heap in range(1, limit + 1):
        reachable = {values[heap - move] for move in moves if move <= heap}
        mex = 0
        while mex in reachable:
            mex += 1
        values.append(mex)
    return values


def main():
    # Illustrative game family for testing the published criterion's scope.
    for horizon in (9, 99, 1001):
        first_unchecked = horizon + 1
        baseline = grundy_values((1,), first_unchecked)
        challenger = grundy_values((1, first_unchecked), first_unchecked)
        matches = sum(a == b for a, b in zip(baseline[:horizon + 1], challenger[:horizon + 1]))
        assert matches == horizon + 1
        assert baseline[first_unchecked] == 0
        assert challenger[first_unchecked] == 2
        print(f'Exact matches: {matches}/{horizon + 1} for heaps 0 through {horizon}')
        print(f'Heap {first_unchecked}: baseline nimber 0 (loss), challenger nimber 2 (win)')


if __name__ == '__main__':
    main()
