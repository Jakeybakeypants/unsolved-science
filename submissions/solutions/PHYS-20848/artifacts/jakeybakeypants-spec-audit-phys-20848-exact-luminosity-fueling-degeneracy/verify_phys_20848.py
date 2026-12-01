from fractions import Fraction as Q


def model(slope, efficiency):
    radii = (1, 2, 4, 8, 16)
    supply = Q(1, 100)
    # Mass rates are in units of Eddington luminosity divided by c squared.
    inflow = tuple(supply * Q(r, radii[-1]) ** slope for r in radii)
    wind = tuple(outer - inner for inner, outer in zip(inflow, inflow[1:]))
    assert all(loss > 0 for loss in wind)
    assert inflow[0] + sum(wind) == supply
    assert 0 < efficiency <= Q(1, 20)
    # The wind is nonradiating in this toy budget.
    return inflow[-1], inflow[0], sum(wind), efficiency * inflow[0]


a = model(1, Q(1, 320))
b = model(2, Q(1, 20))
assert a[0] == b[0] == Q(1, 100)
assert a[3] == b[3] == Q(1, 512000)
assert a[1] / b[1] == 16
assert a[2] != b[2]
print('Shared outer mass supply:', a[0])
print('Shared bolometric luminosity divided by Eddington luminosity:', a[3])
print('Inner mass rates:', a[1], 'vs', b[1])
print('Wind mass loss as a fraction of outer supply:', a[2] / a[0], 'vs', b[2] / b[0])
print('Inner mass-rate ratio:', a[1] / b[1])
print('Exact agreement on both observables does not identify inner fueling.')
