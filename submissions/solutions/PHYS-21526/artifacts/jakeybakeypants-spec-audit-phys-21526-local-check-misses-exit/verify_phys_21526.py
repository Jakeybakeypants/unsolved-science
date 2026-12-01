from fractions import Fraction as Q

# Time N is measured in e-folds. The dimensionless field obeys
# dX = v dN + sqrt(2D) dW. Inflation ends at either interval endpoint.
# The expected inflating-volume density evolves by A = D*d^2 - v*d + g.
# On (-L/2, L/2), its positive Dirichlet mode is
# exp(a*x)*sin(k*(x + L/2)), with a = v/(2D) and k = pi/L.
# Factoring out exp(a*x), the two coefficients of A applied to the mode
# are computed below. Since the mode is positive inside the interval,
# its eigenvalue is principal. A point start at x=0 has positive overlap
# with the principal mode of the adjoint in both cases.

def principal_growth(length_in_pi, drift, diffusion, volume_rate):
    k = 1 / length_in_pi
    a = drift / (2 * diffusion)
    sine = diffusion * (a * a - k * k) - drift * a + volume_rate
    cosine = (2 * diffusion * a - drift) * k
    assert cosine == 0
    return sine


def main():
    v, d, g = Q(1), Q(1), Q(3)
    local_kick_variance = 2 * d
    local_drift_squared = v * v
    assert local_kick_variance > local_drift_squared
    print('Both models start at x=0 and have the same local generator, D=1 and v=1.')
    print(f'Exact local kick variance per e-fold: {local_kick_variance}; squared drift per e-fold: {local_drift_squared}')
    narrow = principal_growth(Q(1, 2), v, d, g)
    wide = principal_growth(Q(1), v, d, g)
    assert narrow == Q(-5, 4) and wide == Q(7, 4)
    print(f'Absorbing interval of length pi/2: expected inflating-volume exponent {narrow} (decay)')
    print(f'Absorbing interval of length pi:   expected inflating-volume exponent {wide} (growth)')
    print('Identical exact local data give opposite global volume-growth verdicts.')


if __name__ == '__main__':
    main()
