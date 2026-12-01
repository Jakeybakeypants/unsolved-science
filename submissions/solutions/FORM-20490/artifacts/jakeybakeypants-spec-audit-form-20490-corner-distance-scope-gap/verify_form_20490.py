from collections import deque


def hanoi_neighbors(state, pegs):
    # Coordinates run from largest disk to smallest disk.
    for i, src in enumerate(state):
        smaller = state[i + 1:]
        if src not in smaller:
            for dst in range(pegs):
                if dst != src and dst not in smaller:
                    yield state[:i] + (dst,) + smaller


def sierpinski_neighbors(state, pegs):
    # At the first differing coordinate, swap the two symbols in the suffix.
    for i, src in enumerate(state):
        suffix = state[i + 1:]
        for dst in range(pegs):
            if dst != src and suffix == (dst,) * len(suffix):
                yield state[:i] + (dst,) + (src,) * len(suffix)


def corner_distance(neighbors, pegs, disks):
    start, goal = (0,) * disks, (1,) * disks
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        state, distance = queue.popleft()
        if state == goal:
            return distance
        for other in neighbors(state, pegs):
            if other not in seen:
                seen.add(other)
                queue.append((other, distance + 1))
    raise AssertionError('Unreachable corner')


def compare(pegs, disks):
    h = corner_distance(hanoi_neighbors, pegs, disks)
    s = corner_distance(sierpinski_neighbors, pegs, disks)
    print(f'p={pegs}, n={disks}: Hanoi={h}, Sierpinski={s}, substitution error={s - h}')
    return h, s


def main():
    baseline = [(3, n) for n in range(1, 8)] + [(4, 1), (4, 2)]
    for pegs, disks in baseline:
        h, s = compare(pegs, disks)
        assert h == s == (1 << disks) - 1
    print(f'Exact Hanoi checks matched by the Sierpinski substitute: {len(baseline)}/{len(baseline)}')
    h, s = compare(4, 3)
    assert (h, s) == (5, 7)
    print(f'At four pegs and three disks, the substitute overstates the true Hanoi distance by {100 * (s - h) // h} percent.')


if __name__ == '__main__':
    main()
