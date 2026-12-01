from fractions import Fraction as F

# Rows describe the 50-55 km and 55-60 km layers.
# Columns are column mass loadings, in mg per square metre,
# of two aerosol populations containing 75% and 90% acid by mass.
profiles = (((100, 0), (0, 100)), ((0, 100), (100, 0)))
acid_fractions = (F(3, 4), F(9, 10))


def population_columns(profile):
    return tuple(map(sum, zip(*profile)))


def acid_mass(loadings):
    return sum(m * f for m, f in zip(loadings, acid_fractions))


columns_a, columns_b = map(population_columns, profiles)
assert columns_a == columns_b == (100, 100)
assert all(sum(layer) == 100 for profile in profiles for layer in profile)
bulk = acid_mass(columns_a) / sum(columns_a)
lower = tuple(acid_mass(profile[0]) / sum(profile[0]) for profile in profiles)
gap = abs(lower[0] - lower[1])
assert bulk == F(33, 40) and gap == F(3, 20)

# Each population has its own mass extinction spectrum, fixed with altitude.
# Optical depth is a dot product with the population columns. A zero
# coefficient difference proves equality for arbitrary extinction spectra.
coeff_delta = tuple(a - b for a, b in zip(columns_a, columns_b))
assert coeff_delta == (0, 0)
print(f'Population columns A and B: {columns_a} mg/m^2')
print(f'Optical-depth coefficient difference: {coeff_delta}')
print('Direct-beam transmission is identical at every wavelength in this model.')
print(f'Bulk acid fraction in both profiles: {100 * bulk}%')
print(f'Lower-layer acid fractions: {100 * lower[0]}% vs {100 * lower[1]}%')
print(f'Lower-layer disagreement: {100 * gap} percentage points')
