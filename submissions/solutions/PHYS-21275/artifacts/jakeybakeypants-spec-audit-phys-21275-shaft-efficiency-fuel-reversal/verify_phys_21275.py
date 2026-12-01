from fractions import Fraction as F

# Ideal actuator-disk comparison at a shared flight condition, in SI units.
thrust, speed, rho = F(10000), F(200), F(1)
useful_power = thrust * speed


def disk(induced):
    area = thrust / (2 * rho * induced * (speed + induced))
    assert 2 * rho * area * induced * (speed + induced) == thrust
    shaft_power = thrust * (speed + induced)
    return area, shaft_power, useful_power / shaft_power


open_area, open_shaft, open_prop = disk(F(20))
ref_area, ref_shaft, ref_prop = disk(F(40))
assert open_prop > ref_prop
print(f'Matched thrust: {thrust} N; airspeed: {speed} m/s')
print(f'Exact disk areas: candidate {open_area}, reference {ref_area} m^2')
print(f'Exact shaft powers: candidate {open_shaft}, reference {ref_shaft} W')
print(f'Exact propulsive efficiencies: candidate {open_prop}, reference {ref_prop}')

# Net fuel-to-shaft efficiency is not determined by the disk equations.
# Use the same fuel, so fuel-power and fuel-mass-flow ratios are identical.
ref_thermal = F(2, 5)
ref_fuel_power = ref_shaft / ref_thermal
ratios = []
for open_thermal in (F(2, 5), F(1, 3)):
    open_fuel_power = open_shaft / open_thermal
    ratio = open_fuel_power / ref_fuel_power
    ratios.append(ratio)
    change = 100 * (ratio - 1)
    print(f'Candidate fuel-to-shaft efficiency {open_thermal}: fuel-flow ratio {ratio}; exact percent change {change}%')

threshold = ref_thermal * open_shaft / ref_shaft
assert threshold == F(11, 30)
assert F(1, 3) < threshold < F(2, 5)
assert ratios == [F(11, 12), F(11, 10)]
print(f'Break-even candidate fuel-to-shaft efficiency: {threshold}')
print('Identical exact aerodynamic results, opposite fuel-burn rankings.')
