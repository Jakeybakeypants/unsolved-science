from fractions import Fraction as F

# Isotropic momentum shells in the downstream fluid frame.
# Use nonrelativistic units with particle mass and momentum scale equal to 1.
# The shock plane moves toward the upstream region at speed 3.

def audit(t):
    shells = ((1, 7 * t), (2, 1 - 8 * t), (5, t))
    assert all(weight >= 0 for _, weight in shells)
    density = sum(weight for _, weight in shells)
    second_moment = sum(weight * p * p for p, weight in shells)
    # Isotropy gives zero mean velocity and pressure equal to one third
    # of the second moment. Kinetic energy density is half that moment.
    state = (density, F(0), second_moment / 3, second_moment / 2)
    # At fixed p, the direction cosine mu is uniform on [-1, 1].
    # A particle can overtake the plane locally only if p * mu > 3.
    eligible = sum(weight * max(F(0), (1 - F(3, p)) / 2)
                   for p, weight in shells) / density
    return state, eligible

for t in (F(0), F(1, 16), F(1, 8)):
    state, eligible = audit(t)
    assert state == (F(1), F(0), F(4, 3), F(2))
    assert eligible == t / 5
    print(f't={t}: density={state[0]}, mean velocity={state[1]}, '
          f'pressure={state[2]}, energy density={state[3]}, '
          f'return-eligible fraction={eligible}')

print('Exact counterexample: identical bulk moments, but return eligibility ranges from 0 to 1/40 (2.5%).')
print('This is a local kinematic test, not a prediction of injection efficiency or a run of the pending verifier.')