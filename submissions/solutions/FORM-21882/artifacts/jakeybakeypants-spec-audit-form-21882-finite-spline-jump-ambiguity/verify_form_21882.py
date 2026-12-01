from fractions import Fraction
from itertools import pairwise


def hat(x, scale, shift):
    return max(Fraction(0), 1 - abs(scale * x - shift))


def coefficient(pieces, scale, shift):
    knots = [Fraction(shift + offset, scale) for offset in (-1, 0, 1)]
    total = Fraction(0)
    for left, right, height in pieces:
        nodes = [left, *(knot for knot in knots if left < knot < right), right]
        for start, end in pairwise(nodes):
            total += height * (end - start) * (hat(start, scale, shift) + hat(end, scale, shift)) / 2
    return total


def main():
    zero_signal = []
    jump_signal = [(Fraction(i, 64), Fraction(i + 1, 64), height)
                   for i, height in enumerate((1, -2, 1), start=1)]
    probes = [(scale, shift) for scale in (1, 2, 4, 8) for shift in range(scale + 1)]
    errors = [abs(coefficient(jump_signal, scale, shift) - coefficient(zero_signal, scale, shift))
              for scale, shift in probes]
    jumps = [after - before for before, after in pairwise([0, 1, -2, 1, 0])]
    finer_coefficient = coefficient(jump_signal, 64, 1)
    assert len(probes) == 19
    assert max(errors) == 0
    assert jumps == [1, -3, 3, -1]
    assert finer_coefficient == Fraction(1, 128)
    print(f'{len(probes)} exact spline measurements, maximum discrepancy {max(errors)}')
    print(f'Zero signal has no jumps. Other signal has jumps {jumps} at 1/64, 2/64, 3/64, 4/64.')
    print(f'Additional finer-scale coefficient: {finer_coefficient} versus 0')


if __name__ == '__main__':
    main()
