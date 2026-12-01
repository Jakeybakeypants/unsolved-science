from fractions import Fraction as F

# Cycle order: bottom left, top left, top right, bottom right.
# Each cell holds one unit of solid volume, split between coarse and fine.
HALF = F(1, 2)
MIXED = ((HALF, HALF),) * 4


def step(state, bias):
    # Advect half of each cell's contents to its clockwise neighbor.
    outgoing = tuple(tuple(v * HALF for v in cell) for cell in state)
    assert tuple(map(sum, outgoing)) == (HALF,) * 4
    new = [[state[i][k] - outgoing[i][k] + outgoing[(i - 1) % 4][k]
            for k in range(2)] for i in range(4)]
    if bias:
        # Exchange equal solid volumes vertically in each column.
        for bottom, top in ((0, 1), (3, 2)):
            source, dest = (bottom, top) if bias > 0 else (top, bottom)
            q = min(new[source][0], new[dest][1]) * HALF
            new[source][0] -= q
            new[source][1] += q
            new[dest][0] += q
            new[dest][1] -= q
    result = tuple(map(tuple, new))
    assert all(min(cell) >= 0 and sum(cell) == 1 for cell in result)
    assert tuple(map(sum, zip(*result))) == (F(2), F(2))
    return result


def coarse_share_on_top(state):
    return (state[1][0] + state[2][0]) / sum(cell[0] for cell in state)


up = (F(1, 6), HALF, F(5, 6), HALF)
print('All cases: clockwise bulk flux = 1/2 per edge per step; vertical exchange adds zero net bulk flux.')
for bias, target, expected in ((1, up, F(2, 3)),
                               (0, (HALF,) * 4, HALF),
                               (-1, tuple(1 - v for v in up), F(1, 3))):
    fixed = tuple((v, 1 - v) for v in target)
    assert step(fixed, bias) == fixed
    assert coarse_share_on_top(fixed) == expected
    state = MIXED
    for _ in range(24):
        state = step(state, bias)
    measured = coarse_share_on_top(state)
    assert abs(measured - expected) < F(1, 10000)
    print(f'bias={bias:+d}: exact stationary coarse share on top={expected}; after 24 steps={measured}')
