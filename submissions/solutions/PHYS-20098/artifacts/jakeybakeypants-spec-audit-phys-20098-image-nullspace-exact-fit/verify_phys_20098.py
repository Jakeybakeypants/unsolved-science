from fractions import Fraction


def observe(scene):
    # Periodic discrete incoherent imaging with a normalized three-tap PSF.
    return tuple(
        Fraction(scene[i - 1] + 2 * scene[i] + scene[(i + 1) % len(scene)], 4)
        for i in range(len(scene))
    )


def main():
    truth = (1, 3) * 4
    flat = (2,) * 8
    phase_reversed = (3, 1) * 4
    data = observe(truth)
    print('Toy imaging operator with exact rational arithmetic')
    for name, candidate in (('flat', flat), ('phase reversed', phase_reversed)):
        residual = sum(abs(a - b) for a, b in zip(observe(candidate), data))
        object_error = sum(abs(a - b) for a, b in zip(candidate, truth))
        relative_error = Fraction(object_error, sum(truth))
        assert min(candidate) > 0 and sum(candidate) == sum(truth)
        assert residual == 0 and object_error > 0
        print(f'{name}: flux={sum(candidate)}, data L1 residual={residual}, object L1 error={object_error}, relative object L1 error={relative_error}')
    assert truth != flat != phase_reversed and truth != phase_reversed
    assert observe((1, -1) * 4) == (0,) * 8
    print('The alternating spatial mode lies in the exact null space.')


if __name__ == '__main__':
    main()
