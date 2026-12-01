from math import exp, isclose, log

E0 = 100.0  # MPa
E1 = 95.0   # MPa at one second
strain = 0.01
late_time = 3600.0
threshold = 50.0  # Illustrative one-hour modulus criterion, not a catalog rule


def candidate(e_inf):
    e_branch = E0 - e_inf
    tau = -1.0 / log((E1 - e_inf) / e_branch)
    viscosity = e_branch * tau
    assert min(e_inf, e_branch, tau, viscosity) > 0.0
    return e_inf, e_branch, tau


def modulus(material, time):
    e_inf, e_branch, tau = material
    return e_inf + e_branch * exp(-time / tau)


a = candidate(90.0)
b = candidate(5.0)
for time, target in ((0.0, E0), (1.0, E1)):
    stress_a = strain * modulus(a, time)
    stress_b = strain * modulus(b, time)
    assert isclose(stress_a, strain * target, rel_tol=1e-12)
    assert isclose(stress_b, strain * target, rel_tol=1e-12)
    print(f'Screen at {time:g} s: A = {stress_a:.6f} MPa, B = {stress_b:.6f} MPa')

late_a, late_b = (modulus(m, late_time) for m in (a, b))
assert late_a > threshold > late_b
assert isclose(late_a / late_b, 18.0, rel_tol=1e-12)
print(f'At one hour: A = {late_a:.6f} MPa, B = {late_b:.6f} MPa, ratio = {late_a / late_b:.1f}x')
print('Illustrative minimum of 50 MPa at one hour: A passes, B fails')
