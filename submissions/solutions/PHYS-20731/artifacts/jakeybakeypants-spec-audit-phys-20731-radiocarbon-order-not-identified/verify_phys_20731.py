from math import isclose, sqrt
from statistics import mean

# Synthetic conventional radiocarbon ages in years BP, with known assay SD.
# In a monotone calibration window, larger atmospheric-equivalent BP means older.
# Each stage measures separate replicates of the same two reservoir-affected materials.
stages = (
    ((2375, 2390, 2410, 2425), (2475, 2490, 2510, 2525)),
    ((2382, 2394, 2406, 2418), (2482, 2494, 2506, 2518)),
)
sigma = 20
models = (
    ('A older', (2350, 2250), (50, 250)),
    ('B older', (2250, 2350), (150, 150)),
)

def assay_means(model):
    return tuple(age + offset for age, offset in zip(model[1], model[2]))

def chi_square(stage, predicted):
    return sum(((value - mu) / sigma) ** 2
               for series, mu in zip(stage, predicted) for value in series)

predictions = [assay_means(model) for model in models]
assert predictions[0] == predictions[1] == (2400, 2500)
for label, ages, offsets in models:
    print(f'{label}: atmospheric A-B = {ages[0] - ages[1]:+d} BP years; offsets = {offsets}')
for name, stage in zip(('analytical screening', 'independent lab replication'), stages):
    scores = [chi_square(stage, predicted) for predicted in predictions]
    ratio = -0.5 * (scores[0] - scores[1])
    print(f'{name}: chi-square = {scores[0]:.3f} versus {scores[1]:.3f}; log likelihood ratio = {ratio:.3f}')
    assert isclose(scores[0], scores[1], abs_tol=1e-12)

pooled = [tuple(value for stage in stages for value in stage[site]) for site in range(2)]
contrast = mean(pooled[0]) - mean(pooled[1])
se = sigma * sqrt(sum(1 / len(series) for series in pooled))
print(f'Assay A-B = {contrast:+.0f} BP years, SE = {se:.0f}; naive z = {contrast / se:+.1f}')
# At the shared assay means, age contrast equals assay contrast minus offset contrast.
# Bounding each offset in [0, 300] lets the offset contrast range from -300 to +300.
lower, upper = contrast - 300, contrast + 300
print(f'Atmospheric A-B compatible with the same assay means: [{lower:+.0f}, {upper:+.0f}] BP years')
assert lower < 0 < upper
