from fractions import Fraction as F


def derivative_numerator(p, k):
    # Differentiate p(x)/(1+x^2)^k and return the new numerator.
    out = [0] * (len(p) + 1)
    for j, a in enumerate(p):
        if j:
            out[j - 1] += j * a
        out[j + 1] += (j - 2 * k) * a
    return tuple(out)


def integral_linear(a, b, slope, intercept):
    return slope * (b*b - a*a) / 2 + intercept * (b - a)


def main():
    p = derivative_numerator((1,), 1)
    p2 = derivative_numerator(p, 2)
    assert p2 == (-2, 0, 6)
    print('Exact identity: phi = 1/(1+x^2), phi_second = (6*x^2-2)/(1+x^2)^3')
    print('For L = -d_x^2 + 1 + phi_second/phi, L phi = phi.')

    radius, horizon = F(2), F(3)
    left = radius + horizon + 1
    middle, right = left + 1, left + 2
    assert left > radius + horizon
    print(f'Observation box: |x| <= {radius}, 0 <= t <= {horizon}; causal initial radius <= {radius + horizon}.')
    print(f'Initial displacement is zero; initial velocity is supported on [{left}, {right}].')
    print('Finite propagation: both state components agree exactly with the zero solution throughout the box.')

    # The velocity is (1+x^2) times a unit triangular tent.
    # Multiplication by phi cancels the factor before integration.
    projection = integral_linear(left, middle, F(1), -left)
    projection += integral_linear(middle, right, F(-1), right)
    assert projection == 1
    print(f'Exact initial velocity pairing with phi: {projection}; for the zero solution: 0.')
    print('Mode pairings at time t: (sin(t), cos(t)); squared pair norm: 1.')

    # The exact squared norm of phi is pi/2; use the rational upper bound 22/7 for pi.
    lower_squared = projection**2 / (F(22, 7) / 2)
    assert lower_squared == F(7, 11) > F(3, 4)**2
    print(f'Squared asymptotic global state error against every free state is bounded below by 2/pi > {lower_squared}.')
    print('Zero data scatter; hidden-mode data have global liminf error greater than 3/4 against every free trajectory.')


if __name__ == '__main__':
    main()
