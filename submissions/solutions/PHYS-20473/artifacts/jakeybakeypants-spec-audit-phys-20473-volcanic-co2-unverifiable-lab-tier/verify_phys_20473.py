import math
import random

# PHYS-20473 spec audit. Stdlib only (no numpy needed).
# Part 1: the verification criteria, encoded literally, accept any number.
# Part 2: C vs CO2 mass conflation, a 3.66x error nothing in the spec catches.
# Part 3: observed degassing data cannot identify the global total (synthetic demo).


def criteria_as_written(estimate_mt_per_yr, stage1_reproducible=True,
                        lab_confirmation=False, expert_review_pass=True):
    # 'Two-stage validation: reproducible in-silico / analytical screening
    # followed by experimental lab confirmation or expert review.'
    # No target value, tolerance, uncertainty, unit, or definition of
    # 'subaerial' appears anywhere, so the estimate is never compared to anything.
    stage2 = lab_confirmation or expert_review_pass
    return stage1_reproducible and stage2


print('=== Part 1: criteria accept arbitrary claims ===')
claims = [1e-3, 1.0, 50.0, 300.0, 540.0, 1e4, 1e6]
results = [criteria_as_written(c) for c in claims]
for c, r in zip(claims, results):
    print('claimed global subaerial CO2 flux %12.3f Mt/yr -> accepted=%s' % (c, r))
assert all(results)
print('Span of accepted claims: %.0e x' % (max(claims) / min(claims)))

print()
print('=== Part 2: unit conflation (mass of C vs mass of CO2) ===')
M_C, M_O = 12.011, 15.999
factor = (M_C + 2 * M_O) / M_C
print('CO2/C mass ratio = %.4f' % factor)
claim_as_CO2 = 300.0
claim_as_C = 300.0
print('300 Mt CO2/yr = %.1f Mt C/yr; 300 Mt C/yr = %.1f Mt CO2/yr'
      % (claim_as_CO2 / factor, claim_as_C * factor))
assert abs(factor - 3.664) < 0.01
assert criteria_as_written(claim_as_CO2) and criteria_as_written(claim_as_C * factor)
print('Both unit readings pass; no unit is specified.')

print()
print('=== Part 3: observed data do not identify the global total ===')
rng = random.Random(20473)
N_TOTAL = 1500   # synthetic Holocene-volcano inventory
N_MEAS = 60      # volcanoes with direct plume/diffuse CO2 measurements
flux = [0.05 * math.exp(2.0 * rng.gauss(0.0, 1.0)) for _ in range(N_TOTAL)]
srt = sorted(flux, reverse=True)
observed = srt[:N_MEAS]
detect_limit = observed[-1]
obs_sum = sum(observed)
n_unmeas = N_TOTAL - N_MEAS
true_total = sum(flux)
# Every extrapolation below is consistent with the identical observed dataset:
total_A = obs_sum                             # unmeasured volcanoes emit ~0
total_B = obs_sum + n_unmeas * detect_limit   # all just below detection limit
total_C = obs_sum + n_unmeas * (sum(srt[N_MEAS:]) / n_unmeas)  # synthetic truth
print('observed sum        : %9.1f Mt/yr (n=%d)' % (obs_sum, N_MEAS))
print('scenario A (zero)  : %9.1f Mt/yr' % total_A)
print('scenario B (limit) : %9.1f Mt/yr' % total_B)
print('synthetic truth    : %9.1f Mt/yr' % true_total)
ratio = total_B / total_A
print('B/A ratio from identical observations: %.2f' % ratio)
assert ratio > 2.0
assert criteria_as_written(total_A) and criteria_as_written(total_B)
assert abs(total_C - true_total) < 1e-6
print('Both extrapolations pass the stated criteria even though they differ by %.1fx.' % ratio)
print()
print('CONCLUSION: tier3_hybrid_lab / protocol_peer_review cannot verify a global')
print('field-flux estimate. There is no lab-confirmable observable, no numeric')
print('target, and the lab-or-expert-review clause makes stage 2 trivially satisfiable.')
