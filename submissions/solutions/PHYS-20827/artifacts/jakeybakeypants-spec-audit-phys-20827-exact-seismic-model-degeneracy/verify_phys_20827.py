from fractions import Fraction as F

# Each layer is (thickness in km, density in g/cm^3, P speed, S speed).
# Speeds are in km/s. The layers are ordered from top to bottom.
a = ((F(100), F(11, 2), F(14), F(15, 2)),
     (F(100), F(28, 5), F(27, 2), F(7)))
scales = (F(21, 20), F(19, 20))
b = tuple((h * s, rho / s, vp * s, vs * s)
          for (h, rho, vp, vs), s in zip(a, scales))

def signature(model, mode):
    # At normal incidence each layer propagator depends only on h/v and rho*v.
    return tuple((layer[0] / layer[mode], layer[1] * layer[mode])
                 for layer in model)

def shear_modulus(layer):
    return layer[1] * layer[3] ** 2

for model in (a, b):
    assert sum(layer[0] for layer in model) == 200
    for h, rho, vp, vs in model:
        assert min(h, rho, vp, vs) > 0
        assert rho * (vp ** 2 - F(4, 3) * vs ** 2) > 0

for label, mode in (('P', 2), ('S', 3)):
    assert signature(a, mode) == signature(b, mode)
    print(f'{label}: identical ordered (travel time, impedance) pairs:')
    for time, impedance in signature(a, mode):
        print(f'  {time} s, {impedance} g/cm^3 km/s')
print('With identical external media, all normal-incidence P and S reflection and transmission responses agree at every frequency.')

assert b[0][0] - a[0][0] == 5
assert shear_modulus(b[1]) / shear_modulus(a[1]) == F(19, 20)
print(f'Internal boundary depth changes from {a[0][0]} to {b[0][0]} km below the top.')
print(f'Basal shear modulus changes from {shear_modulus(a[1])} to {shear_modulus(b[1])} GPa, a 5 percent decrease.')

# For a transmitted P ray at horizontal slowness p, the offset through
# the stack is sum(h*p*vp/sqrt(1-(p*vp)^2)). Its derivative at p=0 is sum(h*vp).
slope_a, slope_b = (sum(h * vp for h, rho, vp, vs in model) for model in (a, b))
assert slope_b - slope_a == F(95, 8)
print(f'Off-normal P-ray offset slopes at zero horizontal slowness differ: {slope_a} vs {slope_b} km^2/s.')