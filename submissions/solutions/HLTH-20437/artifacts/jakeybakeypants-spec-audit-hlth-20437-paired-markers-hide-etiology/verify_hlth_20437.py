from fractions import Fraction as F

# Cell order: both positive, MRI only, CSF only, neither.
# Each row gives conditional phenotype counts per 100 for an etiology.
worlds = {
    'low': ((22, 38, 38, 2), (38, 2, 2, 58)),
    'high': ((58, 2, 2, 38), (2, 38, 38, 22)),
}

def screen_signature(rows):
    assert all(sum(row) == 100 and min(row) > 0 for row in rows)
    pooled = tuple(F(a + b, 200) for a, b in zip(*rows))
    single_marker_rates = tuple(
        (F(both + mri, 100), F(both + csf, 100))
        for both, mri, csf, neither in rows
    )
    return pooled, single_marker_rates

signatures = [screen_signature(rows) for rows in worlds.values()]
assert signatures[0] == signatures[1]
pooled, rates = signatures[0]
print('Identical pooled MRI/CSF joint distributions:', [str(p) for p in pooled])
print('Identical individual-marker positive rates by etiology:', [[str(p) for p in row] for row in rates])
print('Illustrative likelihood of two unselected independent dual-positive cases in either world:', pooled[0] ** 2)
posteriors = {}
for name, (a, b) in worlds.items():
    # Equal etiology prevalence in both worlds.
    posterior = F(a[0], a[0] + b[0])
    posteriors[name] = posterior
    decision = 'A' if posterior > F(1, 2) else 'B'
    print(f'{name}: P(A given MRI+ and CSF+) = {posterior} ({float(posterior):.2%}); equal-loss decision = {decision}')
assert posteriors['low'] < F(1, 2) < posteriors['high']
gap = posteriors['high'] - posteriors['low']
assert gap == F(3, 5)
print(f'Proof: identical screen inputs and single-marker validation rates; posterior gap = {float(gap) * 100:.0f} percentage points, with opposite etiologic decisions.')
