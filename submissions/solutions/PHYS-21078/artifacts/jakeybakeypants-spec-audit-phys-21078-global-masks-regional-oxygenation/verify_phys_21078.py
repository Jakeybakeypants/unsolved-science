from math import isclose

# Reduced model of peripheral VA-ECMO with two arterial territories.
# Flows are L/min; oxygen contents are mL O2/dL blood.
def state(upper_ecmo_flow):
    ecmo_flow, native_flow, upper_flow = 3.0, 2.0, 1.0
    ecmo_content, native_content = 20.0, 12.0
    total_flow = ecmo_flow + native_flow
    lower_flow = total_flow - upper_flow
    upper_native_flow = upper_flow - upper_ecmo_flow
    lower_ecmo_flow = ecmo_flow - upper_ecmo_flow
    lower_native_flow = native_flow - upper_native_flow
    assert min(upper_ecmo_flow, upper_native_flow, lower_ecmo_flow, lower_native_flow) > 0
    assert isclose(lower_ecmo_flow + lower_native_flow, lower_flow)
    upper_content = (upper_ecmo_flow * ecmo_content + upper_native_flow * native_content) / upper_flow
    lower_content = (lower_ecmo_flow * ecmo_content + lower_native_flow * native_content) / lower_flow
    upper_delivery = 10 * upper_flow * upper_content
    lower_delivery = 10 * lower_flow * lower_content
    delivery = upper_delivery + lower_delivery
    assert isclose(delivery, 10 * (ecmo_flow * ecmo_content + native_flow * native_content))

    # Hold regional oxygen consumption fixed, then mix venous return.
    upper_use, lower_use = 50.0, 240.0
    upper_venous = upper_content - upper_use / (10 * upper_flow)
    lower_venous = lower_content - lower_use / (10 * lower_flow)
    assert min(upper_venous, lower_venous) > 0
    mixed_venous = (upper_venous * upper_flow + lower_venous * lower_flow) / total_flow
    assert mixed_venous < native_content < ecmo_content
    ecmo_addition = 10 * ecmo_flow * (ecmo_content - mixed_venous)
    native_addition = 10 * native_flow * (native_content - mixed_venous)
    assert isclose(ecmo_addition + native_addition, upper_use + lower_use)
    observed = (ecmo_flow, native_flow, upper_flow, ecmo_content, native_content, delivery, delivery / (10 * total_flow), mixed_venous, upper_use + lower_use, ecmo_addition)
    return observed, upper_content, upper_delivery


a, b = state(0.1), state(0.9)
assert all(isclose(x, y, rel_tol=0, abs_tol=1e-10) for x, y in zip(a[0], b[0]))
assert isclose(abs(a[1] - b[1]), 6.4)
assert a[1] < 16.0 < b[1]
print('Both cases: ECMO/native flow = 3/2 L/min; upper flow = 1 L/min')
print('Both cases: ECMO/native outlet content = 20/12 mL O2/dL')
print(f'Both cases: total delivery = {a[0][5]:.1f} mL O2/min; mean arterial content = {a[0][6]:.1f} mL O2/dL')
print(f'Both cases: mixed venous content = {a[0][7]:.1f} mL O2/dL; total consumption = {a[0][8]:.1f} mL O2/min')
print(f'Upper territory A vs B: content {a[1]:.1f} vs {b[1]:.1f} mL O2/dL; delivery {a[2]:.1f} vs {b[2]:.1f} mL O2/min')
print('Illustrative upper-territory threshold of 16 mL O2/dL: A fails, B passes; the shared global mean exceeds 16 in both.')
print(f'Any point prediction from the shared observations has worst-case upper-content error of at least {abs(a[1] - b[1]) / 2:.1f} mL O2/dL on this pair.')
