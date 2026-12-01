from fractions import Fraction as Q


# Poisson is a test fixture for the unit-ball verification criterion,
# not an attribution of a particular equation to the cited paper.
radii_squared = tuple(Q(i, 8) ** 2 for i in range(8))


def jet(s):
    # Return h, h', h'' for h(s) = (1-s) times the fourth power
    # of the product of the differences from sampled squared radii.
    value, first, second = 1 - s, Q(-1), Q(0)
    for t in radii_squared:
        for _ in range(4):
            d = s - t
            value, first, second = d * value, d * first + value, d * second + 2 * first
    return value, first, second


def perturbation_residual(s):
    _, first, second = jet(s)
    return -4 * (first + s * second)


def main():
    # A nonzero degree-32 polynomial cannot vanish at 63 distinct points.
    for k in range(1, 64):
        x = Q(k, 64)
        witness_s = x * x
        delta = perturbation_residual(witness_s)
        if delta:
            break
    else:
        raise AssertionError('No nonzero residual witness found')

    scale = 1 / abs(delta)
    samples = {(Q(0), Q(0))}
    for k in range(1, 8):
        r = Q(k, 8)
        samples.update(((r, Q(0)), (-r, Q(0)), (Q(0), r), (Q(0), -r)))

    for a, b in samples:
        s = a * a + b * b
        assert jet(s) == (0, 0, 0)
        assert 4 + scale * perturbation_residual(s) == 4
    assert jet(Q(1))[0] == 0
    assert scale > 0
    assert (x, Q(0)) not in samples
    observed = 4 + scale * perturbation_residual(witness_s)
    assert abs(observed - 4) == 1

    print(f'Exact interior checks passed: {len(samples)}/{len(samples)}')
    print('Both candidates vanish on the entire unit circle and are positive inside.')
    print('Both candidates agree in value and derivatives through order two at every sampled point.')
    print(f'At ({x}, 0), target negative Laplacian = 4, candidate = {observed}, exact error = {abs(observed - 4)}')


if __name__ == '__main__':
    main()
