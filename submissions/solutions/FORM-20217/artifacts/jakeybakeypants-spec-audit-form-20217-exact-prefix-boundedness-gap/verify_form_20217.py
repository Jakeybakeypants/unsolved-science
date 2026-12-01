from fractions import Fraction as Q


def step(a, b, c):
    return (3 * c * c + 4 * a * b) / (7 * a)


def orbit(initial, last_index):
    values = list(initial)
    while len(values) <= last_index:
        values.append(step(*values[-3:]))
    return values


def main():
    print('Exact finite-prefix test: every observed term is in (0, 1]')
    print('Same fixed recurrence for every horizon: (3*c^2 + 4*a*b)/(7*a)')
    for horizon in (8, 64, 256, 1024):
        scale = Q(1, 2 ** horizon)
        stationary = orbit((Q(1), Q(1), Q(1)), horizon + 16)
        growing = orbit((scale, 2 * scale, 4 * scale), horizon + 16)
        for trace in (stationary, growing):
            prefix = trace[:horizon + 1]
            assert all(0 < value <= 1 for value in prefix)
            assert max(prefix) == 1
        assert all(value == 1 for value in stationary)
        assert all(value == scale * 2 ** n for n, value in enumerate(growing))
        assert growing[horizon + 1] == 2
        assert growing[horizon + 16] == 65536
        print(f'Indices 0 through {horizon}: both pass, both maxima = 1; gap at index {horizon + 1}: stationary = 1, growing = 2; growing at index {horizon + 16} = 65536')
    assert step(Q(1), Q(1), Q(1)) == 1
    assert step(Q(1), Q(2), Q(4)) == 8
    print('Unboundedness follows by induction: for every t > 0, step(t, 2*t, 4*t) = (48+8)*t^2/(7*t) = 8*t.')


if __name__ == '__main__':
    main()
