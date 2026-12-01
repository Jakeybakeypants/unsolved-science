from fractions import Fraction as Q


def radial_factor(s, candidate):
    if candidate == 'good':
        return Q(-1)
    return -(s - 1) * (s - 4) / 4


def field(x, y, z, candidate):
    s = y*y + z*z
    a = radial_factor(s, candidate)
    return x*(1 - x*x), a*y - z, y + a*z


def radial_derivative(s, candidate):
    return 2*s*radial_factor(s, candidate)


def equilibrium_signature(candidate):
    # The transverse velocity dotted with (-z, y) equals s.
    # Thus every equilibrium has y = z = 0. Then x*(1 - x*x) = 0.
    a = radial_factor(Q(0), candidate)
    signature = []
    for x in (-1, 0, 1):
        assert field(x, Q(0), Q(0), candidate) == (0, 0, 0)
        # At y = z = 0 only the constant term of the radial factor
        # contributes to the transverse Jacobian.
        jacobian = ((1 - 3*x*x, 0, 0), (0, a, -1), (0, 1, a))
        signature.append((x, jacobian))
    return signature


def main():
    assert equilibrium_signature('good') == equilibrium_signature('bad')
    print('Both systems: exactly 3 equilibria, identical Jacobians, 2 sinks and 1 saddle.')
    for y, z in ((2, 0), (0, 2), (-2, 0), (0, -2)):
        dx, dy, dz = field(1, Q(y), Q(z), 'bad')
        assert (dx, dy, dz) == (0, -z, y)
        assert y*dz - z*dy == 4
    assert radial_factor(Q(4), 'bad') == 0
    assert radial_derivative(Q(2), 'bad') == 2
    assert radial_derivative(Q(5), 'bad') == -10
    assert radial_derivative(Q(4), 'good') == -8
    # Exactly: s' = -s*(s - 1)*(s - 4)/2 for the bad system.
    # For all s > 1, it points toward s = 4. Angular velocity is 1.
    # For all x > 0, x' = x*(1 - x*x) points toward x = 1.
    print('Bad system: attracting period-2*pi orbit at x=1, radius=2; basin includes all x>0 and radius>1.')
    print('Good system: s prime = -2*s, so every x>0 trajectory converges to (1,0,0).')
    print('From (1,2,0), squared distance to the target sink stays exactly 4 in the bad system and tends to 0 in the good system.')


if __name__ == '__main__':
    main()
