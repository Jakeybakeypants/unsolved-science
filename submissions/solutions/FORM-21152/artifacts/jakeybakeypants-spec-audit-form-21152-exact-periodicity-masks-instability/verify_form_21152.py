from fractions import Fraction as F


def characteristic(a):
    # Faddeev-LeVerrier, descending coefficient order.
    n = len(a)
    b = [[F(i == j) for j in range(n)] for i in range(n)]
    coeff = [F(1)]
    for k in range(1, n + 1):
        b = [[sum(a[i][h] * b[h][j] for h in range(n))
              for j in range(n)] for i in range(n)]
        c = -sum(b[i][i] for i in range(n)) / k
        coeff.append(c)
        for i in range(n):
            b[i][i] += c
    return coeff


def audit(label, m):
    # Physical coordinates are (x, sqrt(3)*y); side length, G,
    # total mass and angular speed are all 1.
    q = [(F(0), F(0)), (F(1), F(0)), (F(1, 2), F(1, 2))]
    h = (1, 3)
    assert sum(m) == 1 and min(m) > 0
    center = [sum(m[i] * q[i][a] for i in range(3)) for a in range(2)]
    jac = [[F(0) for _ in range(6)] for _ in range(6)]
    residual = []
    for i in range(3):
        r = [q[i][a] - center[a] for a in range(2)]
        for j in range(3):
            if i == j:
                continue
            d = [q[j][a] - q[i][a] for a in range(2)]
            assert sum(h[a] * d[a]**2 for a in range(2)) == 1
            for a in range(2):
                r[a] += m[j] * d[a]
                for b in range(2):
                    v = m[j] * (int(a == b) - 3 * d[a] * h[b] * d[b])
                    jac[2*i+a][2*j+b] += v
                    jac[2*i+a][2*i+b] -= v
        residual.extend(r)
    assert not any(residual)
    # The force is rotation equivariant, so zero residual verifies the
    # entire rigid rotation and exact return at physical time 2*pi.
    # Relative coordinates remove translation. Use physical time
    # t = sqrt(3)*s so the rotating-frame matrix is rational.
    a = [[F(0) for _ in range(8)] for _ in range(8)]
    coriolis = ((0, 6), (-2, 0))
    for i in range(4):
        a[i][4+i] = F(1)
        for j in range(4):
            a[4+i][j] = 3 * (int(i == j) + jac[i+2][j+2] - jac[i%2][j+2])
            if i // 2 == j // 2:
                a[4+i][4+j] = F(coriolis[i%2][j%2])
    beta = sum(m[i]*m[j] for i in range(3) for j in range(i+1, 3))
    c = F(243, 4) * beta
    coeff = characteristic(a)
    assert coeff == [1, 0, 6, 0, 9+c, 0, 3*c, 0, 0]
    # z^2*(z^2+3) times the shape quartic in scaled time.
    # In physical time the shape quartic is lambda^4+lambda^2+27*beta/4.
    disc = 1 - 27*beta
    print(f'{label}: exact closure at 2*pi, squared side length=1, force residual=0')
    print(f'  Exact relative characteristic coefficients: {[str(x) for x in coeff]}')
    print(f'  Shape discriminant={disc}; positive constant term={27*beta/4}')
    if disc < 0:
        # For w=lambda^2, Re(w)=-1/2 and abs(w)^2=27*beta/4.
        assert 27*beta/4 == F(9, 4)
        growth_sq = (F(3, 2) - F(1, 2)) / 2
        assert growth_sq == F(1, 2)
        print(f'  Unstable shape mode: physical growth rate squared={growth_sq}; Floquet multiplier modulus=exp(sqrt(2)*pi) > 1')
    else:
        assert 0 < disc < 1
        print('  Both roots in lambda^2 are negative; all four shape exponents are purely imaginary.')
    return disc


assert audit('Equal masses', [F(1, 3)] * 3) == -8
assert audit('Unequal masses', [F(98, 100), F(1, 100), F(1, 100)]) == F(4681, 10000)
print('Same exact return and force-balance verdicts, different transverse spectra.')
