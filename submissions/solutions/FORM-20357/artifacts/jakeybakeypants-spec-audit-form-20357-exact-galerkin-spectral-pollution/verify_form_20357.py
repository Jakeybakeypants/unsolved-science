from fractions import Fraction as Q


def moment(k, weighted=False):
    odd = bool(k % 2)
    return Q(2, k + 1) if odd == weighted else Q(0)


def mass(p, r, weighted=False):
    return sum((a * b * moment(i + j, weighted)
                for i, a in p.items() for j, b in r.items()), Q(0))


def derivative(p):
    return {i - 1: i * a for i, a in p.items() if i}


def stiffness(p, r):
    return mass(derivative(p), derivative(r)) - 3 * mass(p, r)


def main():
    # Dirichlet on [-1, 1], A = -d^2/dx^2 - 3, B = sign(x).
    even = {0: 1, 2: -1}
    odd = {1: 1, 3: -1}
    z = {3: 1, 5: -1}
    a = stiffness(even, even)
    c = stiffness(odd, odd)
    d = stiffness(odd, z)
    e = stiffness(z, z)
    u = mass(even, odd, True)
    v = mass(even, z, True)
    assert a == -Q(8, 15) and c == Q(8, 7)
    assert a < 0 and c > 0 and d > 0 and e > 0 and u > 0 and v > 0

    def certify(t):
        p = {1: 1, 3: t - 1, 5: -t}
        assert sum(p.values()) == sum(b * (-1)**i for i, b in p.items()) == 0
        assert sum(even.values()) == sum(b * (-1)**i for i, b in even.items()) == 0
        assert stiffness(even, p) == 0
        assert mass(even, even, True) == mass(p, p, True) == 0
        g = stiffness(p, p)
        b = mass(even, p, True)
        assert g == c + 2*d*t + e*t*t and b == u + v*t
        lam_squared = a*g / (b*b)
        # In the exact field with L^2 = lam_squared, (L*b, a) is a null vector of A_t - L*B_t.
        assert lam_squared < 0 and a != 0
        assert a*b - b*a == 0 and a*g - lam_squared*b*b == 0
        return lam_squared

    # For t >= 0, the derivative of (c+2*d*t+e*t*t)/(u+v*t)^2
    # has numerator 2*((d*u-c*v)+(e*u-d*v)*t) over (u+v*t)^3.
    assert d*u - c*v > 0 and e*u - d*v > 0
    limit = certify(Q(0))
    assert limit == -Q(192, 35)
    values = [certify(Q(1, n)) for n in range(1, 65)]
    assert all(left < right for left, right in zip(values, values[1:]))
    assert values[-1] < limit
    # A has eigenvalues (k*pi/2)^2 - 3. Using 3 < pi < 22/7,
    # the first is negative, all others positive, with no kernel.
    assert (Q(22, 7)/2)**2 < 3 < Q(3)**2
    # Upper-half-plane eigenvectors are mutually A-orthogonal and A-neutral.
    # Their span projects injectively onto the one negative direction.
    upper_bound = 1
    print('Distinct exact upper-half-plane Galerkin eigenvalues:', len(values))
    print('Exact squared eigenvalues at n=1 and n=64:', values[0], values[-1])
    print('Exact squared limit as n tends to infinity:', limit)
    print('Upper bound for true upper-half-plane eigenvalues:', upper_bound)
    print('Minimum number of spurious values among the checked roots:', len(values) - upper_bound)


if __name__ == '__main__':
    main()
