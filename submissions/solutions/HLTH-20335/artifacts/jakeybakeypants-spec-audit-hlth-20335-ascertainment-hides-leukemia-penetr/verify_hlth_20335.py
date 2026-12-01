from fractions import Fraction as F


def observed_counts(total, risk, include_case, include_noncase):
    cases = total * risk * include_case
    noncases = total * (1 - risk) * include_noncase
    return cases, noncases, total - cases - noncases


def brier(risk, prediction):
    return risk * (1 - prediction) ** 2 + (1 - risk) * prediction ** 2


# Synthetic carriers with a common age horizon and no censoring.
# The endpoint is leukemia by the horizon. Only enrolled outcomes are seen.
total = 10000
risk_a, risk_b = F(4, 5), F(1, 5)
a = observed_counts(total, risk_a, F(1, 5), F(1, 5))
b = observed_counts(total, risk_b, F(4, 5), F(1, 20))
assert a == b == (1600, 400, 8000)
selected_risk = a[0] / (a[0] + a[1])
baseline = F(1, 2)
candidate = F(4, 5)
selected_base = brier(selected_risk, baseline)
selected_candidate = brier(selected_risk, candidate)
pop_base = brier(risk_b, baseline)
pop_candidate = brier(risk_b, candidate)
assert selected_candidate < selected_base < pop_candidate
assert pop_base < pop_candidate
print('Identical observable counts in both worlds:', tuple(map(int, a)))
print('Counts are enrolled cases, enrolled noncases, and unenrolled carriers.')
print(f'True population risks: A={float(risk_a):.2f}, B={float(risk_b):.2f}')
print(f'Enrolled Brier: baseline={float(selected_base):.2f}, candidate={float(selected_candidate):.2f}')
print(f'Population Brier in B: baseline={float(pop_base):.2f}, candidate={float(pop_candidate):.2f}')
print(f'Population calibration error in B: {float(abs(candidate - risk_b)):.2f}')
print('The baseline is illustrative; no catalog verifier was run.')
