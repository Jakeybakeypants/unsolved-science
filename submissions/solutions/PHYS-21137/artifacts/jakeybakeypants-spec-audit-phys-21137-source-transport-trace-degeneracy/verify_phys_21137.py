from fractions import Fraction as F
from math import exp, pi, sqrt


def family(root_d, a, mass):
    root_d, a, mass = map(F, (root_d, a, mass))
    assert min(root_d, a, mass) > 0
    d = root_d ** 2
    amp = mass / root_d
    # n = amp * exp(-c(x)/t) / sqrt(pi*t), with c(x) = p0 + p1*x + p2*x*x.
    p0, p1, p2 = a*a/4, a/(2*root_d), 1/(4*d)
    # Match every coefficient in c = D*(c')^2 and D*c'' = 1/2.
    assert (p0, p1, p2) == (d*p1*p1, 4*d*p1*p2, 4*d*p2*p2)
    assert 2*d*p2 == F(1, 2)
    # The boundary flux is mass*a*exp(-a*a/(4*t))/(2*sqrt(pi)*t**1.5).
    # Its integral is mass by substitution u = a/(2*sqrt(t)).
    assert d*amp*p1 == mass*a/2

    def trace(x):
        return amp, p0 + p1*x + p2*x*x

    return d, mass, trace


def density_at_one(trace):
    amp, c = trace
    return float(amp) * exp(-float(c)) / sqrt(pi)


def main():
    d1, m1, first = family(1, 1, 1)
    d2, m2, second = family(2, F(3, 2), 2)
    assert first(1) == second(1) == (F(1), F(1))
    assert d2/d1 == 4 and m2/m1 == 2
    assert first(2)[0] == second(2)[0]
    log_ratio = first(2)[1] - second(2)[1]
    assert log_ratio == F(11, 16)
    print('Exact PDE and boundary-flux coefficient checks passed for both models.')
    print('At x=1: both traces equal exp(-1/t)/sqrt(pi*t) for every t > 0.')
    print(f'Diffusivities: {d1} vs {d2}; integrated injections: {m1} vs {m2}.')
    print(f'At x=2, t=1: densities {density_at_one(first(2)):.9f} vs {density_at_one(second(2)):.9f}.')
    print(f'Exact log density ratio there: {log_ratio}; density ratio: {exp(float(log_ratio)):.6f}.')


if __name__ == '__main__':
    main()
