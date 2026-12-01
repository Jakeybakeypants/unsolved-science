from math import expm1, isclose

Q_SAT = 20e-12
TAU = 0.25
CAPACITANCE = 10e-12
I0 = Q_SAT / TAU
T = 10 * TAU


def balance(t, suppression, leakage):
    # Forward current: I0 - suppression*q. Return current: leakage*q.
    rate = suppression + leakage
    q = -I0 * expm1(-rate * t) / rate
    integral_q = (I0 * t - q) / rate
    forward = I0 * t - suppression * integral_q
    returned = leakage * integral_q
    assert I0 - suppression * q >= 0
    assert returned >= 0
    assert isclose(forward - returned, q, rel_tol=1e-12, abs_tol=1e-24)
    return q, forward, returned


model_a = (1 / TAU, 0.0)
model_b = (0.0, 1 / TAU)
max_gap = max(abs(balance(T * k / 1000, *model_a)[0] - balance(T * k / 1000, *model_b)[0]) for k in range(1001))
a = balance(T, *model_a)
b = balance(T, *model_b)
ratio = b[1] / a[1]
assert max_gap == 0.0
assert ratio > 10.0
assert b[2] > 180e-12
print(f'Maximum net droplet charge difference over 1001 times: {max_gap:.6g} C')
print(f'Model A, transfer suppression: net={a[0]*1e12:.6f}, forward={a[1]*1e12:.6f}, returned={a[2]*1e12:.6f} pC')
print(f'Model B, passive return: net={b[0]*1e12:.6f}, forward={b[1]*1e12:.6f}, returned={b[2]*1e12:.6f} pC')
print(f'Forward transfer ratio B/A: {ratio:.6f}')
print(f'Model B return resistance: {TAU / CAPACITANCE / 1e9:.3f} Gohm')
print(f'Independent return-current reading at endpoint: A=0, B={b[0]*model_b[1]*1e12:.6f} pA')
