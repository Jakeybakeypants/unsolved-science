from math import isclose

# Linear piezoelectric actuator driven by an ideal voltage source.
# k: actuator stiffness in N/m; d: free stroke per volt in m/V.
# C: free capacitance in F; K: external spring stiffness in N/m.
d = 1e-6
C = 2e-6
K = 1e5
V = 100.0


def response(k, voltage, spring):
    # The fixed-voltage potential is k*(x-d*voltage)**2/2
    # plus spring*x*x/2 minus C*voltage*voltage/2.
    x = k * d * voltage / (k + spring)
    q = k * d * (x - d * voltage) + C * voltage
    assert isclose(k * (x - d * voltage) + spring * x, 0.0, abs_tol=1e-12)
    return x, q, spring * x * x / 2


soft, stiff = 1e4, 1e6
for k in (soft, stiff):
    # Positive clamped capacitance makes the underlying stored energy
    # k*x*x/2 + (q-k*d*x)**2/(2*(C-k*d*d)) positive definite.
    assert C - k * d * d > 0

# The formulas reduce to x=d*voltage and q=C*voltage for any unloaded drive.
for voltage in range(0, 101):
    a = response(soft, voltage, 0.0)
    b = response(stiff, voltage, 0.0)
    assert isclose(a[0], b[0], rel_tol=1e-12)
    assert isclose(a[1], b[1], rel_tol=1e-12)

loaded = []
for name, k in (('soft', soft), ('stiff', stiff)):
    free_x, free_q, _ = response(k, V, 0.0)
    load_x, _, energy = response(k, V, K)
    proxy_pass = free_x >= 90e-6
    load_pass = load_x >= 50e-6
    assert proxy_pass
    loaded.append((load_pass, energy))
    print(f'{name}: free stroke={free_x*1e6:.3f} um, free charge={free_q*1e6:.3f} uC, illustrative free-stroke pass={proxy_pass}')
    print(f'{name}: loaded stroke={load_x*1e6:.3f} um, spring energy={energy*1e6:.3f} uJ, illustrative loaded-stroke pass={load_pass}')

assert not loaded[0][0] and loaded[1][0]
ratio = loaded[1][1] / loaded[0][1]
assert isclose(ratio, 100.0, rel_tol=1e-12)
print(f'Identical unloaded voltage sweeps; {ratio:.1f}x difference in energy delivered to the same spring.')
print('The thresholds illustrate a missing constraint; neither is a catalog rule.')
