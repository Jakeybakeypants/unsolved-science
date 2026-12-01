from fractions import Fraction as Q

# Flat rectangular three-torus with periods (1, 1, L).
# A fiber at height z has area 1 and is totally geodesic.
L = Q(24)
width = Q(2)

def mass(varifold):
    return sum(varifold.values(), Q(0))

def squared_distance_moment(varifold):
    return sum(weight * min(z, L - z)**2 for z, weight in varifold.items())

# Exact width certificate. The slab sweepout has maximum area 2.
# For a half-volume set, let f(z) be its slice area, m and M its
# essential bounds, and d = 1 - (M - m). Its mean slice area is 1/2.
# The perimeter component in the circle direction is at least 2(1-d)
# by periodic total variation. The component in the square-torus
# directions is at least the integral of sqrt(min(f, 1-f)).
# To see the slice bound, take a slice of area a <= 1/2, complementing
# if necessary. If neither axis has a positive measure of full fibers,
# slicing gives perimeter at least twice the larger nonempty projection
# measure, hence at least 2 sqrt(a). Otherwise almost every transverse
# fiber is nonempty, at most a of them are full, and perimeter is at
# least 2(1-a) >= sqrt(a).
# Either m >= d/2 or 1-M >= d/2. In the first case f <= 3/4 on at
# least a third of the circle by the mean bound; there min(f,1-f) >= d/4.
# The second case follows by replacing f with 1-f. Thus the horizontal
# perimeter component is at least L sqrt(d)/6. The norm of the pair of
# component bounds is a lower bound on total perimeter.
# Every fundamental mod-2 sweepout lifts to sets from empty to full,
# so it must contain a half-volume set. The following coefficients
# certify P^2 >= 4(1-d)^2 + (L/6)^2 d >= 4 on the entire unit interval.
coefficients = (Q(4), (L/6)**2 - 8, Q(4))
assert coefficients[0] == width**2 and all(c >= 0 for c in coefficients)

unit_sheets = {Q(0): 1, L/2: 1}
double_sheet = {Q(0): 2}
assert mass(unit_sheets) == mass(double_sheet) == width
assert max(unit_sheets.values()) == 1 and max(double_sheet.values()) == 2
assert sum(w % 2 for w in double_sheet.values()) == 0
print('Exact first width:', width)
print('Half-volume perimeter squared lower bound coefficients:', coefficients)
print('At the exact width, stationary fiber weights:', tuple(unit_sheets.values()), 'versus', tuple(double_sheet.values()))
print('Squared-distance moments about the zero fiber:', squared_distance_moment(unit_sheets), 'versus', squared_distance_moment(double_sheet))

# Boundaries of shrinking slabs in the same optimal sweepout retain
# mass 2. Their two fibers converge to the same fiber as varifolds,
# although the mod-2 cycles converge flatly to zero.
for n in (2, 4, 8, 16, 32):
    z = Q(1, n)
    boundary = {Q(0): 1, z: 1}
    assert mass(boundary) == width
    assert squared_distance_moment(boundary) == Q(1, n*n)
    print('Slab volume:', z, '| boundary mass:', mass(boundary), '| squared-distance moment:', squared_distance_moment(boundary))
