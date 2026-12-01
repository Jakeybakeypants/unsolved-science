from fractions import Fraction as F


# Both models use the same reversible two-state apolar orientation process.
# The states align with the director or its transverse axis, respectively.
stationary = (F(19, 20), F(1, 20))
flip_rates = (F(1, 20), F(19, 20))
assert stationary[0] * flip_rates[0] == stationary[1] * flip_rates[1]
order = stationary[0] - stationary[1]


def diffusion_along_axes(local_parallel, local_perpendicular):
    # Each orientation carries a positive diffusion tensor. A flip swaps axes.
    # For stationary switching and zero drift, the exact second moments are
    # twice the lag times the stationary averages of the tensor entries.
    assert local_parallel > local_perpendicular > 0
    aligned, transverse = stationary
    return (
        aligned * local_parallel + transverse * local_perpendicular,
        aligned * local_perpendicular + transverse * local_parallel,
    )


def main():
    # The ordinary and reentrant windows are assumed independently assigned.
    ordinary = diffusion_along_axes(F(5, 2), F(3, 2))
    reentrant_a = diffusion_along_axes(F(7, 2), F(1, 2))
    reentrant_b = diffusion_along_axes(F(9, 4), F(7, 4))
    tensors = (ordinary, reentrant_a, reentrant_b)
    assert all(sum(tensor) == 4 for tensor in tensors)
    ratio_a = reentrant_a[0] / ordinary[0]
    ratio_b = reentrant_b[0] / ordinary[0]
    assert ratio_a == F(67, 49) and ratio_b == F(89, 98)
    assert ratio_b < 1 < ratio_a
    print(f'Identical stationary orientational order: {float(order):.3f}')
    print('Exact pooled MSD in every case: 8 times the lag')
    for lag in (F(1, 10), F(1), F(10)):
        values = tuple(2 * lag * sum(tensor) for tensor in tensors)
        assert values == (8 * lag,) * 3
        print(f'Lag {float(lag):g}, pooled MSD {float(values[0]):g} in all cases')
    print(f'Ordinary director diffusivity: {float(ordinary[0]):.3f}')
    print(f'Reentrant A director diffusivity: {float(reentrant_a[0]):.3f}, change {float(ratio_a - 1):+.2%}')
    print(f'Reentrant B director diffusivity: {float(reentrant_b[0]):.3f}, change {float(ratio_b - 1):+.2%}')


if __name__ == '__main__':
    main()
