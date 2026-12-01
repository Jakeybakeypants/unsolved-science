from fractions import Fraction as Q


def audit_row(m):
    # Flat torus in period-one coordinates, with metric diag(a*a, b*b).
    a = Q(m*m - 1, m*m + 1)
    b = Q(2*m, m*m + 1)
    assert 0 < a < 1 and 0 < b < 1
    ricci_lower_bound = Q(0)  # Constant metric coefficients give zero curvature.
    volume = a*b
    normalized_mass = volume / volume
    diameter_squared = (a*a + b*b) / 4
    assert diameter_squared == Q(1, 4)

    # For circle-coordinate distances u,v in [0,1/2], the torus distance d
    # satisfies a*u <= d <= a*u + b*v. Projection onto the first unit circle
    # therefore has distortion at most max((1-a)/2,b/2).
    projection_distortion = max((1-a)/2, b/2)
    assert projection_distortion == b/2
    # Equal first coordinates and antipodal second coordinates attain it.
    assert projection_distortion**2 == b*b/4
    assert 0 < projection_distortion < Q(1, m)
    assert 0 < volume < Q(2, m)
    return ricci_lower_bound, normalized_mass, diameter_squared, volume, projection_distortion


fixed = audit_row(2)
assert fixed[3] == Q(12, 25)
print('Exact invariant tuple: (Ricci lower bound, normalized mass, diameter squared)')
print('Both sequences, every index:', tuple(map(str, fixed[:3])))
print('Constant sequence: area =', fixed[3], '| limit dimension = 2')
for m in (2, 10, 1000, 1000000):
    row = audit_row(m)
    assert row[:3] == fixed[:3]
    print(f'Varying sequence m={m}: area={row[3]}, projection distortion={row[4]}')
print('For every m >= 2: area < 2/m and projection distortion < 1/m.')
print('The projection is onto and sends normalized area dx dy to circle length dx.')
print('Varying sequence: measured Gromov-Hausdorff limit is the unit-length circle, dimension 1.')