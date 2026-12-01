from fractions import Fraction


def add(*polys):
    out = {}
    for p in polys:
        for key, value in p.items():
            out[key] = out.get(key, 0) + value
    return {key: value for key, value in out.items() if value}


def mul(p, q):
    return add(*({(i + k, j + m): a * b}
                 for (i, j), a in p.items()
                 for (k, m), b in q.items()))


def scale(p, c):
    return {key: c * value for key, value in p.items()}


def derivative(p, axis):
    out = {}
    for (i, j), c in p.items():
        if axis == 't' and i:
            out[i - 1, j] = i * c
        if axis == 'L' and j:
            out[i, j - 1] = j * c
    return out


def at(p, t, L):
    return sum(c * t**i * L**j for (i, j), c in p.items())


# Keys are powers of t and L. Use 0 <= t <= 1 and 3 <= L <= 6.
# Radial diffusion with local loss: f_t = L^2 d_L[(D/L^2) f_L] - lambda f.
A = {(0, 0): 2, (1, 0): -1}
L2 = {(0, 2): 1}
f = mul(A, {(0, 4): 1})
t, L = Fraction(1, 2), 4
fluxes = []
for d in (Fraction(1, 100), Fraction(4, 100)):
    # D/L^2 = d; A * lambda = 12*d*A + 1. Both D and lambda are positive.
    flux = scale(derivative(f, 'L'), -d)
    diffusion = scale(mul(L2, derivative(flux, 'L')), -1)
    loss_numerator = add(scale(A, 12 * d), {(0, 0): 1})
    residual = add(mul(A, derivative(f, 't')), scale(mul(A, diffusion), -1),
                   mul(loss_numerator, f))
    assert residual == {}
    D = d * L**2
    loss = at(loss_numerator, t, L) / at(A, t, L)
    J = at(flux, t, L)
    fluxes.append(J)
    print(f'd={d}: exact polynomial residual = 0; at t={t}, L={L}: '
          f'f={at(f, t, L)}, D={D}, loss rate={loss}, radial flux={J}')

ratio = fluxes[1] / fluxes[0]
assert ratio == 4
print('Density discrepancy is identically zero throughout the domain: both exact solutions are (2-t)*L^4.')
print(f'Radial flux magnitude ratio = {ratio}. No number of noiseless samples of this density distinguishes the models.')
