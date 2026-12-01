from fractions import Fraction as Q

# Ideal axial net-section model. Dimensions are in mm, stresses in MPa.
# A transverse corrosion band spans the full width of the strip.
length, width, thickness = 1000, 50, 2
band_length = 10
yield_stress = 250
service_force = 5000
initial_volume = length * width * thickness
band_fraction = Q(band_length, length)

def loss_fraction(affected_length, depth):
    return affected_length * width * depth / initial_volume

def nominal_yield_force(max_depth):
    return yield_stress * width * (thickness - max_depth)

for step in range(101):
    localized_depth = thickness * Q(9, 10) * Q(step, 100)
    uniform_depth = band_fraction * localized_depth
    uniform_loss = loss_fraction(length, uniform_depth)
    localized_loss = loss_fraction(band_length, localized_depth)
    assert uniform_loss == localized_loss

uniform_force = nominal_yield_force(uniform_depth)
localized_force = nominal_yield_force(localized_depth)
reference_depth = thickness * Q(2, 100)
reference_loss = loss_fraction(length, reference_depth)
reference_force = nominal_yield_force(reference_depth)
assert uniform_loss == localized_loss == Q(9, 1000)
assert uniform_force == 24775 and localized_force == 2500
assert localized_force < service_force < uniform_force
assert localized_loss < reference_loss and localized_force < reference_force

print('Exact mass-loss agreement at 101 checkpoints; the volume formula gives equality at every time.')
print(f'Final mass loss: uniform={float(uniform_loss):.3%}, localized={float(localized_loss):.3%}')
print(f'Nominal net-section yield force: uniform={float(uniform_force):.0f} N, localized={float(localized_force):.0f} N, ratio={float(uniform_force / localized_force):.2f}')
print(f'At {service_force} N the uniform strip passes the nominal yield check and the localized strip fails.')
print(f'Ranking reversal: localized strip at {float(localized_loss):.3%} loss carries {float(localized_force):.0f} N versus a uniform reference at {float(reference_loss):.3%} loss carrying {float(reference_force):.0f} N by the same criterion.')
