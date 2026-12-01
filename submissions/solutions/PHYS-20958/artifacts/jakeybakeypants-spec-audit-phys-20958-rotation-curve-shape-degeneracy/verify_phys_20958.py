from fractions import Fraction as Q


def speed_fourth(r, a, b):
    # In units with GM = 1, v_c squared is R^2 / (R^2 + (a+b)^2)^(3/2).
    # Squaring this nonnegative quantity lets us compare it using rationals.
    return r**4 / (r*r + (a+b)**2)**3


def vertical_frequency_squared(r, a, b):
    # This is the second z derivative of the potential at z = 0.
    s = a + b
    assert r*r + s*s == 169
    return s / (b * 13**3)


sphere = (Q(0), Q(5))
flattened = (Q(4), Q(1))
assert sum(sphere) == sum(flattened) == 5
radii = [Q(i, 8) for i in range(1, 257)]
assert all(speed_fourth(r, *sphere) == speed_fourth(r, *flattened) for r in radii)
r = Q(12)
v2 = Q(144, 2197)
assert speed_fourth(r, *sphere) == speed_fourth(r, *flattened) == v2*v2
n_sphere = vertical_frequency_squared(r, *sphere)
n_flat = vertical_frequency_squared(r, *flattened)
assert n_sphere == Q(1, 2197) and n_flat == Q(5, 2197)
assert n_flat / n_sphere == 5
print(f'Exact midplane speed matches: {len(radii)}/{len(radii)} rational radii; the formula depends only on a+b, so equality holds at every radius.')
print(f'At R=12: circular speed squared is {v2} for both models.')
print(f'At R=12: vertical frequency squared is {n_sphere} for the spherical model and {n_flat} for the flattened model, a factor of {n_flat / n_sphere}.')