from fractions import Fraction as Q

# Axisymmetric thin lens: point mass plus a uniform disk of radius 3.
# Both images are inside the disk, where the reduced deflection is a/x + k*x.
images = (Q(2), Q(-1, 2))

def observables(a, k, source, distance):
    determinants = []
    fermat_rational = []
    for x in images:
        assert 0 < abs(x) < 3
        assert x - a / x - k * x == source
        radial = 1 - k + a / x**2
        tangential = 1 - k - a / x**2
        determinant = radial * tangential
        assert determinant != 0
        determinants.append(determinant)
        fermat_rational.append((x - source)**2 / 2 - k * x**2 / 2)
    flux_ratio = abs(determinants[1] / determinants[0])
    # The delay is represented exactly as c0 + c1*log(4), in units with c=1.
    assert abs(images[0] / images[1]) == 4
    delay = (distance * (fermat_rational[0] - fermat_rational[1]), -distance * a)
    return images, flux_ratio, delay

first = observables(Q(1), Q(0), Q(3, 2), Q(1))
second = observables(Q(1, 2), Q(1, 2), Q(3, 4), Q(2))
assert first == second == (images, Q(16), (Q(-15, 8), Q(-1)))
print('Both models: image positions = 2 and -1/2; flux ratio = 16')
print('Both models: signed time delay = -15/8 - log(4), exactly')
print('Time-delay distances: 1 and 2')
print('At fixed redshifts and dimensionless expansion history, H0(second)/H0(first) = 1/2')
print('Identical listed observables do not identify H0, even at zero tolerance')
