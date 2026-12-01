from fractions import Fraction

# Use a steady spherical wind with constant speed and co-moving silicate dust.
# Mass-loss rates are expressed in units of 4*pi times a common reference rate.
# In consistent units, the dust density is dust_rate / (speed * radius**2).
inner_radius = Fraction(1)
outer_radius = Fraction(10)
speed = Fraction(1)
opacity = Fraction(2)


def dust_rate(total_rate, dust_fraction):
    return total_rate * dust_fraction


def optical_depth(total_rate, dust_fraction):
    radial_integral = 1 / inner_radius - 1 / outer_radius
    return opacity * dust_rate(total_rate, dust_fraction) * radial_integral / speed


wind_a = (Fraction(1), Fraction(1, 100))
wind_b = (Fraction(100), Fraction(1, 10000))
reference_depth = optical_depth(*wind_a)
candidate_depth = optical_depth(*wind_b)
residual = abs(candidate_depth - reference_depth)
rate_ratio = wind_b[0] / wind_a[0]

assert all(rate > 0 and 0 < fraction < 1 for rate, fraction in (wind_a, wind_b))
assert dust_rate(*wind_a) == dust_rate(*wind_b) == Fraction(1, 100)
assert reference_depth == candidate_depth == Fraction(9, 500)
assert residual == 0 and rate_ratio == 100

print(f'Silicate dust mass-loss rate in both winds: {dust_rate(*wind_a)}')
print(f'Radial silicate optical depth in both winds: {reference_depth}')
print(f'Exact optical-depth residual: {residual}')
print(f'Total mass-loss rates: {wind_a[0]} and {wind_b[0]}')
print(f'Candidate-to-reference total mass-loss ratio: {rate_ratio}')
