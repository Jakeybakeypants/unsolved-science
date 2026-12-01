from fractions import Fraction


def bulk_e_squared(v, w):
    # Coefficients of z^-1, z^0, z^1 in (v + w*z)(v + w/z).
    return (v * w, v * v + w * w, v * w)


def winding(v, w):
    # The polynomial q(z) = v + w*z has one root and no poles.
    # The argument principle counts its roots inside the unit circle.
    root = Fraction(-v, w)
    assert abs(root) != 1
    return int(abs(root) < 1)


def open_determinant(v, w, cells):
    # Zero onsite terms; the fixed open cut starts and ends with v bonds.
    # Continuant recurrence at zero energy: D_n = -t^2 D_(n-2).
    prev, curr = 1, 0
    for bond in range(2 * cells - 1):
        t = v if bond % 2 == 0 else w
        prev, curr = curr, -t * t * prev
    return curr


def main():
    a, b = (1, 2), (2, 1)
    symbol_a, symbol_b = bulk_e_squared(*a), bulk_e_squared(*b)
    windings = (winding(*a), winding(*b))
    determinants = (open_determinant(*a, 8), open_determinant(*b, 8))
    assert symbol_a == symbol_b == (2, 5, 2)
    assert windings == (1, 0)
    assert determinants == (1, 65536)
    print('Exact periodic squared-band coefficients for both models:', symbol_a)
    print('Minimum squared band energy for both models:', symbol_a[1] - 2 * symbol_a[0])
    print('Windings in the same unit-cell convention:', windings)
    print('Determinants for the same eight-cell open cut:', determinants)
    print('Exact agreement on the full bulk dispersion does not identify the winding or open-chain spectrum.')


if __name__ == '__main__':
    main()
