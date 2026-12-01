from math import cos, pi, sin, sqrt


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


# A calibrated Wulff body defined by basal and prism planes.
vertices = [(cos(k * pi / 3), sin(k * pi / 3), z)
            for k in range(6) for z in (-1, 1)]
base = [((0, 0, z), 1.0) for z in (-1, 1)]
base += [((cos((k + 0.5) * pi / 3), sin((k + 0.5) * pi / 3), 0),
          sqrt(3) / 2) for k in range(6)]
assert max(abs(max(dot(n, v) for v in vertices) - b) for n, b in base) < 1e-12

# Illustrative inclined form families: threefold rotations plus inversion.
# Starting with the opposite inclination flips the upper azimuths by pi.
tilt = pi / 4
families = [[(s * sin(tilt) * cos(a), s * sin(tilt) * sin(a), s * q * cos(tilt))
             for a in (0, 2 * pi / 3, 4 * pi / 3) for s in (-1, 1)]
            for q in (1, -1)]
supports = [[max(dot(n, v) for v in vertices) for n in family]
            for family in families]
assert all(abs(h - sqrt(2)) < 1e-12 for hs in supports for h in hs)

deltas = []
for label, energies in [('A', (1.6, 1.9)), ('B', (1.9, 1.6))]:
    margin = min(g - h for g, hs in zip(energies, supports) for h in hs)
    assert margin > 0.18
    # A linear functional attains its maximum over the prism at a vertex.
    # Every added plane therefore contains the entire reference body.
    delta = energies[0] - energies[1]
    deltas.append(delta)
    print(f'Model {label}: gamma_plus={energies[0]:.3f}, gamma_minus={energies[1]:.3f}, difference={delta:+.3f}')
    print(f'  All 12 target planes redundant; minimum slack={margin:.6f}')
assert deltas[0] * deltas[1] < 0
print(f'Both models: same indexed Wulff body, 12 vertices, volume={3 * sqrt(3):.6f}, Hausdorff distance=0 by containment')
print('Exact morphology at fixed scale does not identify even the sign of the energy difference.')
