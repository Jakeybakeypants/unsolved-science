from fractions import Fraction as F


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


# Positions are in pc and velocities in km/s. The observer is at the origin.
# The cluster is at rest in this frame. The star is a test particle.
star = (F(0), F(0), F(8000))
center = (F(4), F(0), F(8000))
distance = F(8000)
sightline = tuple(x / distance for x in star)
assert dot(star, star) == distance**2
assert dot(sightline, sightline) == 1

# An idealized imaging and astrometry record without a radial velocity.
# Proper motion is expressed in (km/s)/pc to avoid a unit conversion.
def observe(velocity):
    radial = dot(velocity, sightline)
    tangent = tuple(v - radial * n for v, n in zip(velocity, sightline))
    proper_motion = tuple(v / distance for v in tangent)
    return (sightline, 1 / distance, proper_motion, (F(1, 100), F(1, 80)))


# Plummer potential with scale radius 3 pc and GM = 430 pc (km/s)^2.
offset = tuple(x - y for x, y in zip(star, center))
scale = F(3)
softened_radius = F(5)
assert dot(offset, offset) + scale**2 == softened_radius**2
potential = -F(430) / softened_radius


def energy(velocity):
    return dot(velocity, velocity) / 2 + potential


bound = (F(0), F(6), F(0))
unbound = (F(0), F(6), F(20))
assert observe(bound) == observe(unbound)
assert energy(bound) == -68 and energy(unbound) == 132
print('Identical exact record:', observe(bound))
print('Escape speed squared:', -2 * potential, '(km/s)^2')
print('Specific energies:', energy(bound), 'and', energy(unbound), '(km/s)^2')
print('Opposite binding labels despite identical imaging and astrometry.')
