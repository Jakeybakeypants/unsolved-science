from itertools import product
from math import exp, expm1, isclose, log1p

R = 8.314462618
EA = 40000.0
T_REF = 500.0
VOLUME_L = 0.1
C_REF = 0.1


def exposure(temperature, mass_g, seconds):
    arrhenius = exp(EA / R * (1.0 / T_REF - 1.0 / temperature))
    return arrhenius * mass_g * seconds / (VOLUME_L * C_REF)


def conversion(site_density, turnover, condition):
    return -expm1(-site_density * turnover * exposure(*condition))


def main():
    # Site density is in mol of active sites per g of catalyst.
    # Turnover is in inverse seconds at T_REF and C_REF.
    low_turnover = (2e-4, 1.0)
    screen = list(product((460.0, 500.0, 540.0), (0.05, 0.1), (10.0, 60.0)))
    held_out = list(product((480.0, 520.0), (0.075, 0.2), (5.0, 30.0, 90.0)))
    screen_data = [conversion(*low_turnover, c) for c in screen]
    estimates = [-log1p(-y) / exposure(*c) for c, y in zip(screen, screen_data)]
    fitted_product = sum(estimates) / len(estimates)
    claimed_density = 1e-5
    high_turnover = (claimed_density, fitted_product / claimed_density)
    screen_error = max(abs(conversion(*high_turnover, c) - y)
                       for c, y in zip(screen, screen_data))
    held_out_data = [conversion(*low_turnover, c) for c in held_out]
    held_out_error = max(abs(conversion(*high_turnover, c) - y)
                         for c, y in zip(held_out, held_out_data))
    gate = 10.0
    print(f'Fitted mass-normalized rate at reference conditions: {fitted_product:.8g} mol/(g s)')
    print(f'Screen: {len(screen)} conditions, max absolute conversion error {screen_error:.3e}')
    print(f'Held-out confirmation: {len(held_out)} conditions, max absolute conversion error {held_out_error:.3e}')
    print(f'Held-out conversion range: {min(held_out_data):.4f} to {max(held_out_data):.4f}')
    print(f'Turnover at reference conditions: {low_turnover[1]:.2f} vs {high_turnover[1]:.2f} per second')
    print(f'Illustrative {gate:.0f} per second gate: {low_turnover[1] >= gate} vs {high_turnover[1] >= gate}')
    assert max(screen_error, held_out_error) < 1e-14
    assert min(held_out_data) < 0.01 and max(held_out_data) > 0.4
    assert low_turnover[1] < gate < high_turnover[1]
    assert isclose(high_turnover[1] / low_turnover[1], 20.0, rel_tol=1e-12)
    print('Exact model symmetry: multiplying site density by any positive factor and dividing turnover by it leaves every conversion unchanged.')


if __name__ == '__main__':
    main()
