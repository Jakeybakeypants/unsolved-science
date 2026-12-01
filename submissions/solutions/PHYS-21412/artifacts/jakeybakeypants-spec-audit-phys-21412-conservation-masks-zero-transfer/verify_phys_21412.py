from math import isqrt


def exact_sqrt(n):
    r = isqrt(n)
    assert r * r == n
    return r


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def main():
    # Deep-water gravity-wave dispersion with nondimensional gravity g = 1.
    k = ((49, 0), (-9, 0), (20, 15), (20, -15))
    omega = tuple(exact_sqrt(exact_sqrt(dot(v, v))) for v in k)
    signs = (1, 1, -1, -1)
    kx, ky = tuple(zip(*k))
    assert len(set(k)) == 4 and len(set(omega)) > 1
    assert dot(kx, signs) == dot(ky, signs) == dot(omega, signs) == 0

    # Isolate the four-wave gain-loss term by setting its common prefactor to one.
    # This does not compute the physical coupling or a continuum collision integral.
    n1, n2, n3, n4 = (1, 2, 3, 4)
    gain = n3 * n4 * (n1 + n2)
    loss = n1 * n2 * (n3 + n4)
    reference = tuple(s * (gain - loss) for s in signs)
    zero_solver = (0, 0, 0, 0)
    weights = ((1, 1, 1, 1), omega, kx, ky)
    energy_error_l1 = sum(w * abs(a - b) for w, a, b in zip(omega, reference, zero_solver))

    print('Exact resonant wavevectors:', k)
    print('Exact frequencies:', omega)
    print('Gain and loss:', gain, loss)
    for label, rates in (('normalized quartet', reference), ('zero solver', zero_solver)):
        residuals = tuple(dot(w, rates) for w in weights)
        assert residuals == (0, 0, 0, 0)
        print(label, 'action rates:', rates, 'total action, energy, Px, Py rates:', residuals)
    print('Mode-resolved energy-rate L1 error of zero solver:', energy_error_l1)
    assert reference == (22, 22, -22, -22)
    assert energy_error_l1 == 440


if __name__ == '__main__':
    main()
