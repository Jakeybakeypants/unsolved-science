from fractions import Fraction as F

# Flat FLRW in units where today's critical density is 1.
# Model A has pressureless matter and a cosmological constant.
# Model B keeps half the pressureless matter and assigns the rest
# of the background density and pressure to a canonical scalar.
matter_a = F(3, 10)
matter_b = F(3, 20)
vacuum = F(7, 10)

# Coefficients of (a**-3, 1) in the total density.
scalar_dustlike = matter_a - matter_b
kinetic = (scalar_dustlike / 2, F(0))
potential = (scalar_dustlike / 2, vacuum)
coefficients_a = (matter_a, vacuum)
coefficients_b = (matter_b + kinetic[0] + potential[0], kinetic[1] + potential[1])
assert coefficients_a == coefficients_b
assert (kinetic[0] - potential[0], kinetic[1] - potential[1]) == (0, -vacuum)
assert kinetic[0] > 0

print('Identical H(a)^2/H0^2 coefficients of a**-3 and 1:', *coefficients_a)
for a in (F(1, 10), F(1, 2), F(1), F(2)):
    dust_scaling = a ** -3
    expansion_a = matter_a * dust_scaling + vacuum
    kinetic_density = kinetic[0] * dust_scaling
    potential_density = potential[0] * dust_scaling + potential[1]
    expansion_b = matter_b * dust_scaling + kinetic_density + potential_density
    residual = expansion_b - expansion_a
    assert residual == 0
    print(f'a={a}: expansion A={expansion_a}, B={expansion_b}, exact residual={residual}')

# Present scalar equation of state and actual pressureless matter differ.
scalar_w_today = -vacuum / (scalar_dustlike + vacuum)
assert scalar_w_today == F(-14, 17)
assert matter_a == 2 * matter_b
print(f'Pressureless matter today: A={matter_a}, B={matter_b}; ratio={matter_a / matter_b}')
print(f'Explicit cosmological constant density: A={vacuum}, B=0')
print(f'Scalar equation of state today in B: {scalar_w_today}')
