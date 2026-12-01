from collections import Counter

period = 40
reference = {0, 1, 4, 10, 12, 17}
other = {0, 1, 8, 11, 13, 17}

def autocorrelation(motif):
    counts = Counter((x - y) % period for x in motif for y in motif)
    return tuple(counts[d] for d in range(period))

# In the equal-scatterer kinematic model, each diffraction intensity
# is the Fourier transform of this exact integer autocorrelation.
c_ref = autocorrelation(reference)
c_other = autocorrelation(other)
residual = sum(abs(a - b) for a, b in zip(c_ref, c_other))
assert residual == 0

# Check all changes of origin and both orientations of the row.
min_site_mismatches = min(
    len(reference ^ {(sign * x + shift) % period for x in other})
    for sign in (1, -1)
    for shift in range(period)
)
assert min_site_mismatches > 0

def triple_count(motif):
    return sum(
        (x + sign) % period in motif and (x + 4 * sign) % period in motif
        for x in motif for sign in (1, -1)
    )

triples = (triple_count(reference), triple_count(other))
assert triples == (1, 0)
print(f'Exact autocorrelation L1 residual across {period} lags: {residual}')
print('Kinematic diffraction intensity residual: exactly zero at every reciprocal order')
print(f'Minimum occupied-site symmetric difference across {2 * period} origin/orientation choices: {min_site_mismatches}')
print(f'Translation- and reflection-invariant triple counts: {triples[0]} versus {triples[1]}')
