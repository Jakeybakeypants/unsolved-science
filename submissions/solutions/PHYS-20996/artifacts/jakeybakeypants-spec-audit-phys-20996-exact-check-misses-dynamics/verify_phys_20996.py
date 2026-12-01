from fractions import Fraction


def initial_state(w):
    # Flat FLRW with zero bare cosmological constant and 8 pi G / 3 = 1.
    # Compare expanding solutions at the same normalized initial state.
    a = Fraction(1)
    h = Fraction(1)
    rho = Fraction(1)
    pressure = w * rho
    acceleration = -a * (rho + 3 * pressure) / 2
    density_rate = -3 * h * (rho + pressure)
    friedmann_residual = h**2 - rho
    constraint_rate = 2 * h * (acceleration / a - h**2) - density_rate
    assert friedmann_residual == constraint_rate == 0
    return (a, h, rho, friedmann_residual), acceleration, density_rate


def main():
    vacuum = initial_state(Fraction(-1))
    radiation = initial_state(Fraction(1, 3))
    assert vacuum[0] == radiation[0]
    assert (vacuum[1], radiation[1]) == (1, -1)
    assert (vacuum[2], radiation[2]) == (0, -4)
    a, h, rho, residual = vacuum[0]
    print(f'Both models: a={a}, H={h}, rho={rho}, exact Friedmann residual={residual}')
    print(f'Accelerations: vacuum={vacuum[1]}, radiation={radiation[1]}')
    print(f'Density derivatives: vacuum={vacuum[2]}, radiation={radiation[2]}')
    print(f'Absolute acceleration discrepancy: {abs(vacuum[1] - radiation[1])}')
    print('An exact constraint check accepts both states while they give opposite answers to whether expansion accelerates.')


if __name__ == '__main__':
    main()
