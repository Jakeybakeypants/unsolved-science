from fractions import Fraction as Q


def robin_trace(point, amplitude):
    x, y, z = map(Q, point)
    assert x*x + y*y + z*z == 1
    # On a ray, u(r) = 1/r + amplitude*x*y/r**3.
    # The outward normal of the exterior domain points inward radially.
    trace = 1 + amplitude*x*y
    normal_derivative = 1 + 3*amplitude*x*y
    return trace + normal_derivative


def main():
    # Both modes are harmonic outside the ball and decay at infinity.
    # The second is the Kelvin transform of the harmonic polynomial X*Y.
    samples = [(1, 0, 0), (-1, 0, 0), (0, 1, 0),
               (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    witness = (Q(3, 5), Q(4, 5), Q(0))
    target = Q(2)
    for amplitude in (1, 1000):
        sampled_error = max(abs(robin_trace(p, amplitude) - target)
                            for p in samples)
        witness_error = abs(robin_trace(witness, amplitude) - target)
        assert sampled_error == 0
        assert robin_trace(witness, 0) == target
        assert witness_error == Q(48*amplitude, 25)
        print(f'Amplitude {amplitude}, exact error at {len(samples)} nodes = '
              f'{sampled_error}, exact error at the witness = {witness_error}')


if __name__ == '__main__':
    main()
