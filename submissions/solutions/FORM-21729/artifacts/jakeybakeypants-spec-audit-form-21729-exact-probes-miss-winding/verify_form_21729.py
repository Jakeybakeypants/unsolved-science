from fractions import Fraction


def main():
    coordinates = [Fraction(index, 32) for index in range(32)]
    probes = [(x, y) for x in coordinates for y in coordinates]
    heights = sorted({y for _, y in probes} | {Fraction(0), Fraction(1)})
    gap_start, gap_end = max(zip(heights, heights[1:]), key=lambda pair: pair[1] - pair[0])
    margin = (gap_end - gap_start) / 3
    lower, upper = gap_start + margin, gap_end - margin

    def shear_lift(y):
        period = y // 1
        phase = y - period
        ramp = min(Fraction(1), max(Fraction(0), (phase - lower) / (upper - lower)))
        return period + ramp

    def twist(x, y):
        return (x + shear_lift(y)) % 1, y

    def inverse(x, y):
        return (x - shear_lift(y)) % 1, y

    matches = sum(twist(x, y) == (x, y) for x, y in probes)
    assert matches == len(probes)
    midpoint = (lower + upper) / 2
    witness = (Fraction(0), midpoint)
    image = twist(*witness)
    assert image[0] == Fraction(1, 2)
    assert inverse(*image) == witness

    identity_winding = (0, 1)
    twist_winding = (shear_lift(Fraction(1)) - shear_lift(Fraction(0)), 1)
    assert twist_winding == (1, 1)
    print(f'Exact point-image matches: {matches}/{len(probes)}')
    print(f'Twist transition interval: ({lower}, {upper}); off-grid x displacement: {image[0]}')
    print(f'Vertical loop winding under identity: {identity_winding}')
    print(f'Vertical loop winding under twist: ({twist_winding[0]}, {twist_winding[1]})')


if __name__ == '__main__':
    main()
