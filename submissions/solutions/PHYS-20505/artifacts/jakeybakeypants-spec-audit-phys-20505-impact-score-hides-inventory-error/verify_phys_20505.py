def scale(row, units):
    return tuple(units * value for value in row)


def impact(row):
    return sum(mass * factor for mass, factor in zip(row, (1, 28, 265)))


def l1(left, right):
    return sum(abs(x - y) for x, y in zip(left, right))


# Illustrative kg of CO2, CH4, and N2O per functional unit.
# The integer characterization factors are fixed for this synthetic benchmark.
reference = (1, 265, 1)
public_baseline = (2, 264, 1)
proxy_candidate = (238, 1, 28)
scales = (1, 2, 3, 5, 8, 13)
base_score = candidate_score = base_l1 = candidate_l1 = 0
for units in scales:
    truth, base, candidate = (scale(row, units) for row in (reference, public_baseline, proxy_candidate))
    assert min(candidate) >= 0
    assert sum(candidate) == sum(base) == sum(truth)
    base_score += abs(impact(base) - impact(truth))
    candidate_score += abs(impact(candidate) - impact(truth))
    base_l1 += l1(base, truth)
    candidate_l1 += l1(candidate, truth)

assert (base_score, candidate_score) == (864, 0)
assert (base_l1, candidate_l1) == (64, 16896)
assert candidate_l1 == 264 * base_l1
n = len(scales)
print('Synthetic benchmark illustrating the written criterion; not a live verifier test.')
print(f'Climate-impact MAE (kg CO2e), baseline -> candidate: {base_score/n:g} -> {candidate_score/n:g}')
print(f'Mean flow-wise L1 error (kg), baseline -> candidate: {base_l1/n:g} -> {candidate_l1/n:g}')
print(f'Inventory error multiplier: {candidate_l1/base_l1:g}x')
print(f'CH4 underprediction in every case: {100 * (reference[1] - proxy_candidate[1]) / reference[1]:.2f}%')
print('Both submissions match reference total emitted mass on every case.')
