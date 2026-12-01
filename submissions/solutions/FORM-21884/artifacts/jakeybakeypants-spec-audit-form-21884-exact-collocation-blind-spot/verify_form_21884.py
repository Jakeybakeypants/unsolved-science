from fractions import Fraction as F


def fields(x, n, add_bump):
    z = max(x - F(1, 2), F(0))
    u = z**4 / 144
    d2 = z**2 / 12
    root = z**2 / 12
    t = n * x - 1
    if add_bump and 0 < t < 1:
        assert z == 0
        p = 4 * t * (1 - t)
        dp = 4 * n * (1 - 2 * t)
        d2p = -8 * n**2
        u += p**4
        d2 += 12 * p**2 * dp**2 + 4 * p**3 * d2p
        root += p**2
    assert root >= 0 and root**2 == u
    return u, d2 - root


def main():
    print('Exact rational collocation versus a global PDE identity')
    print('Equation: u second derivative = sqrt(u), u(0)=0, u(1)=1/2304')
    for n in (8, 64, 512):
        grid = [F(i, n) for i in range(n + 1)]
        reference = [fields(x, n, False) for x in grid]
        impostor = [fields(x, n, True) for x in grid]
        assert reference == impostor
        assert impostor[0][0] == 0 and impostor[-1][0] == F(1, 2304)
        max_residual = max(abs(residual) for _, residual in impostor)
        assert max_residual == 0
        x = F(3, 2 * n)
        assert x not in grid
        assert fields(x, n, False) == (0, 0)
        value, residual = fields(x, n, True)
        assert value == 1 and residual == -32 * n**2 - 1
        print(f'{n + 1} nodes: exact max residual {max_residual}; both boundary values match; at x={x}, impostor u={value}, residual={residual}')


if __name__ == '__main__':
    main()
