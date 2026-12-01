from fractions import Fraction as F

# Two soil layers spanning 0 to 5 cm and 5 to 100 cm.
# The illustrative sensor has nonzero sensitivity to both layers.
weights = (F(19, 20), F(1, 20))
depths_mm = (50, 950)
profiles = ((F(21, 100), F(12, 100)), (F(20, 100), F(31, 100)))

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

assert all(F(0) <= x <= F(2, 5) for p in profiles for x in p)
observation = dot(weights, profiles[0])
residuals = tuple(dot(weights, p) - observation for p in profiles)
storage = tuple(dot(depths_mm, p) for p in profiles)
gap = abs(storage[1] - storage[0])
midpoint = sum(storage) / 2
floor = gap / 2
assert residuals == (0, 0)
assert gap == 180 and floor == 90
assert max(abs(midpoint - s) for s in storage) == floor
print(f'Common sensor reading: {observation} by exact rational arithmetic')
print('Exact observation residuals:', *(str(r) for r in residuals))
print('Water storage in the top metre (mm):', *(str(s) for s in storage))
print(f'Storage gap: {gap} mm')
print(f'Best possible worst-case storage error on this indistinguishable pair: {floor} mm')
print('Any estimator using only this reading must return the same value for both profiles.')