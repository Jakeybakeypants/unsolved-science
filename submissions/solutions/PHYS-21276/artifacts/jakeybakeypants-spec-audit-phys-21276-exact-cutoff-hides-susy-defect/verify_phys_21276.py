def translate(state):
    parity, order, coefficient = state
    return parity, order + 1, coefficient


def supercharge(state, defect_order=None):
    parity, order, coefficient = state
    if parity == 0:
        return 1, order, coefficient
    factor = 2 if order == defect_order else 1
    return 0, order + 1, factor * coefficient


def square(state, defect_order=None):
    return supercharge(supercharge(state, defect_order), defect_order)


def demonstrate(cutoff):
    checked = 0
    for order in range(cutoff):
        for parity in (0, 1):
            state = parity, order, 1
            assert supercharge(state, cutoff) == supercharge(state)
            assert square(state, cutoff) == square(state) == translate(state)
            checked += 1

    omitted = 0, cutoff, 1
    expected = translate(omitted)
    actual = square(omitted, cutoff)
    assert square(omitted) == expected
    assert expected == (0, cutoff + 1, 1)
    assert actual == (0, cutoff + 1, 2)

    boundary = 1, cutoff - 1, 1
    left = supercharge(translate(boundary), cutoff)
    right = translate(supercharge(boundary, cutoff))
    assert left == actual and right == expected
    print(f'Orders 0 through {cutoff - 1}: {checked}/{checked} basis vectors match both S and S^2=T exactly.')
    print(f'Order {cutoff}: coefficient of T(b_{cutoff}) is {expected[2]}, but S^2(b_{cutoff}) gives {actual[2]}.')
    print(f'Translation covariance fails at phi_{cutoff - 1}: S(T(phi)) gives coefficient {left[2]}, while T(S(phi)) gives {right[2]}.')


if __name__ == '__main__':
    for cutoff in (8, 64, 1024):
        demonstrate(cutoff)
