from fractions import Fraction as F


def collective_coefficients(a, b):
    # Coefficients of (1-x) D_A(x) + x D_B(x), in ascending order.
    return a[0], a[1] - a[0] + b[0], b[1] - a[1]


def value(p, x):
    return p[0] + p[1] * x


models = {
    'plus': ((F(1), F(1, 2)), (F(1, 2), F(1, 2))),
    'minus': ((F(1), F(-1, 2)), (F(3, 2), F(-1, 2))),
}

for name, (a, b) in models.items():
    # Affine diffusivities are positive on the full composition interval
    # if they are positive at both endpoints.
    assert all(value(p, x) >= F(1, 2) for p in (a, b) for x in (F(0), F(1)))
    coefficients = collective_coefficients(a, b)
    assert coefficients == (F(1), F(0), F(0))
    print(f'{name}: exact interdiffusivity coefficients {coefficients}')

print('Both models give x(z,t) = 1/2 + exp(-t) * sin(z) / 4 for the same sinusoidal initial profile.')
print('At z=0 and t=n*log(2), x=1/2 and the gradient is rational.')
x = F(1, 2)
for n in range(5):
    gradient = F(1, 4 * 2**n)
    speeds = []
    for a, b in models.values():
        j_a = -value(a, x) * gradient
        j_b = value(b, x) * gradient
        marker_speed = -(j_a + j_b)
        lab_flux_a = j_a + x * marker_speed
        lab_flux_b = j_b + (1 - x) * marker_speed
        assert lab_flux_a == -gradient and lab_flux_b == gradient
        speeds.append(marker_speed)
    assert speeds == [gradient / 2, -gradient / 2]
    print(f'n={n}: identical lab flux of A={-gradient}; marker velocities={speeds[0]} and {speeds[1]}')
    if n == 0:
        assert speeds[0] - speeds[1] == F(1, 4)
