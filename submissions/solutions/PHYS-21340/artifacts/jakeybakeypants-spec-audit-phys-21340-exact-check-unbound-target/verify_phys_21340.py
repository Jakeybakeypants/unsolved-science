from fractions import Fraction as F

# Illustrative ocean-engineering case, not a claimed source-paper question.
# A wall-sided rectangular pontoon floats upright in calm water.
length, beam, height = F(4), F(2), F(2)
rho, gravity, mass = F(1000), F(981, 100), F(8000)


def measure(artifact):
    draft = artifact['draft']
    kg = artifact['kg']
    assert 0 < draft < height and 0 < kg < height
    volume = length * beam * draft
    force_residual = (rho * volume - mass) * gravity
    waterplane_moment = length * beam**3 / 12
    gm = draft / 2 + waterplane_moment / volume - kg
    restoring_stiffness = mass * gravity * gm
    return force_residual, gm, restoring_stiffness


# Two possible exact checks. These do not emulate a deployed verifier.
for label, kg, expected_stiffness in (
    ('low center of gravity', F(2, 3), F(13080)),
    ('high center of gravity', F(1), F(-13080)),
):
    artifact = {'draft': F(1), 'kg': kg}
    residual, gm, stiffness = measure(artifact)
    equilibrium_accepts = residual == 0
    stable_equilibrium_accepts = equilibrium_accepts and stiffness > 0
    assert residual == 0 and stiffness == expected_stiffness
    assert stable_equilibrium_accepts == (expected_stiffness > 0)
    print(f'{label}: force residual={residual} N; GM={gm} m; '
          f'roll restoring stiffness={stiffness} N m/rad; '
          f'equilibrium accepts={equilibrium_accepts}; '
          f'stable equilibrium accepts={stable_equilibrium_accepts}')

print('The same high-center-of-gravity artifact passes one exact predicate and fails the other, without any rounding.')
