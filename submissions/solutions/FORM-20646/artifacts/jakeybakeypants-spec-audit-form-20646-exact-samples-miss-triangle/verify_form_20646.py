from fractions import Fraction
from itertools import product


def membership(x, y, time, scale, long_edge):
    if x == y:
        return Fraction(1)
    distance = scale * (long_edge if abs(x - y) == 2 else 1)
    return time / (time + distance)


def triangle_slack(x, y, z, t, s, scale, long_edge):
    combined = membership(x, z, t + s, scale, long_edge)
    separate = membership(x, y, t, scale, long_edge) * membership(y, z, s, scale, long_edge)
    return combined - separate


def main():
    points = range(3)
    for scale in (1, 10, 100):
        times = [Fraction(scale * i, 8) for i in range(1, 9)]
        slacks = [
            triangle_slack(x, y, z, t, s, scale, 6)
            for x, y, z in product(points, repeat=3)
            for t, s in product(times, repeat=2)
        ]
        witness_time = Fraction(2 * scale)
        combined = membership(0, 2, 2 * witness_time, scale, 6)
        separate = membership(0, 1, witness_time, scale, 6) * membership(1, 2, witness_time, scale, 6)
        assert len(slacks) == 1728 and min(slacks) == 0
        assert combined == Fraction(2, 5) and separate == Fraction(4, 9)
        assert combined - separate == Fraction(-2, 45)
        print(f'Exact bounded-grid checks passed: {len(slacks)}/{len(slacks)}, horizon={scale}, minimum slack={min(slacks)}')
        print(f'Global counterexample at t=s={witness_time}: {combined} < {separate}, slack={combined - separate}')


if __name__ == '__main__':
    main()
