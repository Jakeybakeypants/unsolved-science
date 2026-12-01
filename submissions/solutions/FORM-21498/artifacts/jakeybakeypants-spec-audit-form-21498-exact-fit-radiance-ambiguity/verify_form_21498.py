from fractions import Fraction as F


def forward(radiance, transmission, veiling_light):
    return tuple(
        transmission * channel + (1 - transmission) * background
        for channel, background in zip(radiance, veiling_light)
    )


def mae(left, right):
    return sum(abs(a - b) for a, b in zip(left, right)) / len(left)


def main():
    veiling_light = (F(3, 4),) * 3
    observed = (F(5, 8), F(11, 16), F(19, 32))
    candidates = (
        (F(1, 2), (F(1, 2), F(5, 8), F(7, 16))),
        (F(1, 4), (F(1, 4), F(1, 2), F(1, 8))),
    )
    for transmission, radiance in candidates:
        assert 0 < transmission < 1
        assert all(0 < channel < 1 for channel in radiance)
        residual = mae(forward(radiance, transmission, veiling_light), observed)
        assert residual == 0
        print(f'Transmission {transmission}: exact RGB residual = {residual}')

    first, second = (radiance for _, radiance in candidates)
    separation = mae(first, second)
    assert separation == F(11, 48)
    print(f'Clean RGB MAE between the two scenes = {separation}')

    # Identical inputs force the same estimate. The triangle inequality
    # bounds its worst-case MAE below by half the separation.
    lower_bound = separation / 2
    midpoint = tuple((a + b) / 2 for a, b in zip(first, second))
    assert mae(midpoint, first) == mae(midpoint, second) == lower_bound
    print(f'Sharp worst-case clean RGB MAE for any single estimate = {lower_bound}')


if __name__ == '__main__':
    main()
