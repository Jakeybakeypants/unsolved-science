from fractions import Fraction

# Linear secular model for two ring streamlines.
# Each complex eccentricity is z_j = e_j * exp(i * omega * t).
# Its evolution is dz_j/dt = i * (g_j*z_j + k*(z_other-z_j)
# + f_j*exp(i*omega*t)), with signed external forcing amplitudes f_j.
eccentricity = (Fraction(1, 100), Fraction(1, 50))
free_precession = (Fraction(3), Fraction(9, 2))
pattern_speed = Fraction(4)
forcing_free = (Fraction(1), (Fraction(0), Fraction(0)))
externally_forced = (Fraction(1, 10), (Fraction(9, 1000), Fraction(-9, 1000)))


def residual(coupling, forcing):
    return tuple(
        (pattern_speed - free_precession[j]) * eccentricity[j]
        - coupling * (eccentricity[1 - j] - eccentricity[j])
        - forcing[j]
        for j in range(2)
    )


for label, (coupling, forcing) in (
    ('Unforced mode', forcing_free),
    ('Externally forced mode', externally_forced),
):
    balance = residual(coupling, forcing)
    assert balance == (0, 0)
    print(f'{label}: k={coupling}, forcing={tuple(map(str, forcing))}, '
          f'exact residual={tuple(map(str, balance))}')

# Both balance equations hold at every time because the same phase
# factor multiplies every term. The full eccentricity trajectories agree.
coupling_ratio = forcing_free[0] / externally_forced[0]
external_share = tuple(
    externally_forced[1][j]
    / ((pattern_speed - free_precession[j]) * eccentricity[j])
    for j in range(2)
)
assert coupling_ratio == 10
assert external_share == (Fraction(9, 10), Fraction(9, 10))
print(f'Identical aligned eccentricities {tuple(map(str, eccentricity))} '
      f'and pattern speed {pattern_speed} at a {coupling_ratio}-fold coupling difference.')
print(f'External forcing supplies {external_share[0]} of each required balance term in the weaker-coupling model.')
