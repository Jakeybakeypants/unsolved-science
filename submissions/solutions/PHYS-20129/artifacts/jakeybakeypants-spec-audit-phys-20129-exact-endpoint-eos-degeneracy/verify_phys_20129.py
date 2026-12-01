from fractions import Fraction


def state(tau_root, k, initial_energy):
    # For tau = x cubed and p = (k/3)*energy, the Bjorken solution
    # is energy = initial_energy*x raised to -(3+k).
    x = Fraction(tau_root)
    tau = x**3
    energy = Fraction(initial_energy) / x**(3 + k)
    pressure = Fraction(k, 3) * energy
    energy_derivative = -Fraction(3 + k, 3) * energy / tau
    residual = tau * energy_derivative + energy + pressure
    return tau, energy, pressure, residual


models = ((1, 16), (2, 32))
for k, initial_energy in models:
    # The residual coefficient vanishes identically for every positive x.
    residual_coefficient = -Fraction(3 + k, 3) + 1 + Fraction(k, 3)
    assert residual_coefficient == 0
    for x in (1, Fraction(3, 2), 2):
        assert state(x, k, initial_energy)[3] == 0
    tau, energy, pressure, residual = state(2, k, initial_energy)
    assert tau == 8 and energy == 1
    print(f'p/energy={Fraction(k, 3)}, initial energy={initial_energy}, final energy={energy}, final pressure={pressure}, exact residual={residual}')

_, energy_a, pressure_a, _ = state(2, *models[0])
_, energy_b, pressure_b, _ = state(2, *models[1])
assert energy_a == energy_b and pressure_b == 2 * pressure_a
print(f'Endpoint energy difference={energy_b - energy_a}, endpoint pressure difference={pressure_b - pressure_a}, pressure ratio={pressure_b / pressure_a}')
