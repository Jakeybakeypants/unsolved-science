from fractions import Fraction

# Sparse polynomials keyed by (power of x, exterior-generator mask).
# Generator order: theta1, theta2, eta1, eta2.
def add(*terms):
    out = {}
    for term in terms:
        for key, value in term.items():
            out[key] = out.get(key, 0) + value
    return {key: value for key, value in out.items() if value}


def scale(p, k):
    return {key: k * value for key, value in p.items() if k * value}


def mul(p, q):
    out = {}
    for (i, a), c in p.items():
        for (j, b), d in q.items():
            if a & b:
                continue
            inversions = sum((b & ((1 << bit) - 1)).bit_count()
                             for bit in range(a.bit_length()) if a & (1 << bit))
            key = (i + j, a | b)
            out[key] = out.get(key, 0) + (-1)**inversions * c * d
    return {key: value for key, value in out.items() if value}


def dx(p):
    return {(n - 1, mask): n * value for (n, mask), value in p.items() if n}


def covariant(p, bit):
    # Left odd derivative plus theta_i times the x derivative.
    d = {(n, mask ^ bit): (-1)**((mask & (bit - 1)).bit_count()) * value
         for (n, mask), value in p.items() if mask & bit}
    return add(d, mul({(0, bit): 1}, dx(p)))


def stationary_rhs(phi, a):
    phi2 = mul(phi, phi)
    return add(scale(dx(dx(dx(phi))), -1),
               scale(dx(mul(phi, covariant(covariant(phi, 2), 1))), 3),
               scale(dx(covariant(covariant(phi2, 2), 1)), Fraction(a - 1, 2)),
               scale(mul(phi2, dx(phi)), 3 * a))


full = {(1, 5): 1, (2, 9): 1}
projections = [(p, q) for p in range(-5, 6) for q in range(-5, 6) if p or q]
for a in (-2, 1, 4):
    zeros = sum(not stationary_rhs({(1, 5): p, (2, 5): q}, a)
                for p, q in projections)
    rhs = stationary_rhs(full, a)
    assert zeros == len(projections)
    assert rhs == {(1, 15): 6}
    print(f'a={a}: {zeros}/{len(projections)} rank-one projections have identically zero RHS in x')
    print(f'a={a}: rank-two RHS = +{rhs[(1, 15)]}*x*theta1*theta2*eta1*eta2; Phi_t = 0')
print('Every rank-one projection kills the obstruction because eta1*eta2 maps to p*q*eta^2 = 0.')
