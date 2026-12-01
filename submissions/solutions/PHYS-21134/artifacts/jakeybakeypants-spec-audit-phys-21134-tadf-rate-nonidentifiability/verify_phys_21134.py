from math import exp, sqrt

# All rates are in inverse microseconds. The pulse prepares S=1, T=0.
# Rate order: fluorescence, singlet loss, ISC, RISC, triplet loss.

def transient(rates, times):
    kf, ks, isc, risc, kt = rates
    assert all(rate > 0 for rate in rates)
    a = kf + ks + isc
    d = risc + kt
    gap = sqrt((a - d)**2 + 4 * isc * risc)
    slow = (-a - d + gap) / 2
    fast = (-a - d - gap) / 2
    assert fast < slow < 0
    weight = (d - a + gap) / (2 * gap)
    fluorescence = []
    triplets = []
    for t in times:
        es, ef = exp(slow * t), exp(fast * t)
        fluorescence.append(kf * (weight * es + (1 - weight) * ef))
        triplets.append(isc * (es - ef) / gap)
    return fluorescence, triplets


def rmse(x, y):
    return sqrt(sum((a - b)**2 for a, b in zip(x, y)) / len(x))


times = [i / 1000 for i in range(8001)]
generator = (10, 10, 80, 0.2, 1.8)
wrong = (10, 80, 10, 1.6, 0.4)
baseline = (10, 70, 20, 1.0, 1.0)
i_ref, t_ref = transient(generator, times)
i_wrong, t_wrong = transient(wrong, times)
i_base, _ = transient(baseline, times)
base_error = rmse(i_ref, i_base)
wrong_error = rmse(i_ref, i_wrong)
rate_ratio = wrong[3] / generator[3]
peak_ratio = max(t_ref) / max(t_wrong)
print('Illustrative fluorescence-only score, not a deployed verifier:')
print(f'Baseline RMSE: {base_error:.12g}')
print(f'Wrong-rate model RMSE: {wrong_error:.12g}')
print(f'Wrong-to-true RISC rate ratio: {rate_ratio:.6g}')
print(f'True-to-wrong peak triplet population ratio: {peak_ratio:.6g}')
assert wrong_error == 0.0 and base_error > 0.0
assert rate_ratio == 8.0 and abs(peak_ratio - 8.0) < 1e-12
