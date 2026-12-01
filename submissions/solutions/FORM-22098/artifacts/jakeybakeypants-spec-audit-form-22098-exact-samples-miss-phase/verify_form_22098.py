from fractions import Fraction as F
from math import factorial


def mul(a, b, degree):
    return [sum((a[k] * b[j - k] for k in range(j + 1)), F(0))
            for j in range(degree + 1)]


def graph_jet(n, m, quarter_turns):
    # Taylor coefficients in h around t with n*t = quarter_turns*pi/2.
    # f(t) = (1 - cos(n*t))**m / (m*n).
    degree = 2 * m
    cosine_cycle = (1, 0, -1, 0)
    base = [F(-cosine_cycle[(quarter_turns + k) % 4] * n**k,
              factorial(k)) for k in range(degree + 1)]
    base[0] += 1
    power = [F(1)] + [F(0)] * degree
    for _ in range(m):
        power = mul(power, base, degree)
    return [coefficient / (m * n) for coefficient in power]


def main():
    n, m = 16, 4
    jets = [graph_jet(n, m, 4 * j) for j in range(n)]
    control = [F(0)] * (2 * m)
    assert all(jet[:2 * m] == control for jet in jets)
    assert all(jet[2 * m] > 0 for jet in jets)
    # On the flat complex torus the pulled-back volume form has
    # coefficient 1 + i*f'(t). Its imaginary jets are derivatives of f.
    assert all(all((k + 1) * jet[k + 1] == 0 for k in range(2 * m - 1))
               for jet in jets)
    # The integrated imaginary coefficient is proportional to f(2*pi)-f(0).
    endpoint_delta = graph_jet(n, m, 4 * n)[0] - jets[0][0]
    assert endpoint_delta == 0
    # t = pi/(2*n) is between the first two grid points.
    slope = graph_jet(n, m, 1)[1]
    assert slope == 1
    cos_phase_squared = F(1) / (1 + slope**2)
    assert cos_phase_squared == F(1, 2)
    print(f'Exact grid: {n}/{n} graph jets match the special Lagrangian control through order {2*m-1}')
    print(f'Exact grid: volume-form coefficient jets match through order {2*m-2}')
    print(f'Imaginary period divided by transverse volume: {endpoint_delta}; real period equals the control period')
    print(f'Off grid at pi/{2*n}: volume-form coefficient = 1 + {slope}i; cos(phase)^2 = {cos_phase_squared}')
    print('The control is special Lagrangian; the sampled graph is not.')


if __name__ == '__main__':
    main()
