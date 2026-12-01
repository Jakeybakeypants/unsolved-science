import math

# Stdlib-only demonstration (no numpy needed).
# PHYS-10075 verification: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively beating
# the public baseline.'  No baseline, observable, metric, tolerance or held-out
# data is defined, and verifier_repo is 'pending'.
# We show that two physically different emission mechanisms (thermal blackbody vs
# optically-thin bremsstrahlung) with 2 free parameters each reproduce ANY two
# scalar observables (photon yield, UV/visible ratio) exactly, so a 'beats the
# baseline' benchmark cannot discriminate mechanisms.

h = 6.62607015e-34
c = 2.99792458e8
k = 1.380649e-23
N_PTS = 600
L0, LM, L1 = 200e-9, 400e-9, 800e-9


def integ(f, a, b, n=N_PTS):
    dl = (b - a) / n
    return sum(f(a + (i + 0.5) * dl) for i in range(n)) * dl


def bb_flux(lam, T):
    # photons / m^2 / s / m  (Lambertian exitance)
    x = h * c / (lam * k * T)
    return 2 * math.pi * c / lam ** 4 / math.expm1(x)


def br_shape(lam, T):
    # optically thin free-free photon emissivity per unit wavelength, divided by n^2
    # eps_nu = 6.8e-39 * T^-0.5 * exp(-h nu/kT) [J s^-1 m^-3 Hz^-1, n in cm^-3]
    # photons per dlambda = eps_nu/(h nu) * c/lam^2 = 6.8e-39 T^-0.5 exp(-x)/(h lam)
    x = h * c / (lam * k * T)
    return 6.8e-39 * T ** -0.5 * math.exp(-x) / (h * lam)


def ratio_bb(T):
    return integ(lambda l: bb_flux(l, T), L0, LM) / integ(lambda l: bb_flux(l, T), LM, L1)


def ratio_br(T):
    return integ(lambda l: br_shape(l, T), L0, LM) / integ(lambda l: br_shape(l, T), LM, L1)


# 'Observed' targets generated from a blackbody bubble: T=10000 K, R=0.5 um, tau=100 ps
T_bb, R, tau = 10000.0, 0.5e-6, 100e-12
A = 4 * math.pi * R ** 2
V = 4.0 / 3.0 * math.pi * R ** 3
N_target = A * tau * integ(lambda l: bb_flux(l, T_bb), L0, L1)
ratio_target = ratio_bb(T_bb)
print(f"Targets: photons/flash N = {N_target:.4e}, UV/vis ratio = {ratio_target:.5f}")

# Model B: bremsstrahlung. Solve T_br by bisection (log T) to match the ratio
lo, hi = math.log(1e3), math.log(1e7)
assert (ratio_br(math.exp(lo)) - ratio_target) * (ratio_br(math.exp(hi)) - ratio_target) < 0
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if (ratio_br(math.exp(mid)) - ratio_target) * (ratio_br(math.exp(lo)) - ratio_target) > 0:
        lo = mid
    else:
        hi = mid
T_br = math.exp(0.5 * (lo + hi))

# Solve density n (cm^-3) to match yield: N = n^2 * V * tau * integral(shape)
I_br = integ(lambda l: br_shape(l, T_br), L0, L1)
n = math.sqrt(N_target / (V * tau * I_br))
N_br = n ** 2 * V * tau * I_br

print(f"Model A (blackbody):       T = {T_bb:.0f} K, R = {R*1e6:.2f} um")
print(f"Model B (bremsstrahlung):  T = {T_br:.0f} K, n = {n:.3e} cm^-3 (same volume)")
print(f"Model B yield  = {N_br:.4e}  rel.err = {abs(N_br-N_target)/N_target:.2e}")
print(f"Model B ratio  = {ratio_br(T_br):.5f}  abs.err = {abs(ratio_br(T_br)-ratio_target):.2e}")
print(f"Temperature disagreement between two exactly-fitting mechanisms: factor {T_br/T_bb:.2f}")

assert abs(N_br - N_target) / N_target < 1e-9
assert abs(ratio_br(T_br) - ratio_target) < 1e-6
assert T_br / T_bb > 2.0

# Baseline gaming: with no baseline defined, any scoring function is beaten by a
# free-parameter fit: a 'baseline' that is a fixed-parameter model loses to a fitted one.
baseline_err = abs(N_target - A * tau * integ(lambda l: bb_flux(l, 6000.0), L0, L1)) / N_target
print(f"Arbitrary 'public baseline' (T=6000 K) yield error = {baseline_err:.2f}; fitted models: ~0")
assert baseline_err > 0.5
print("RESULT: two incompatible mechanisms both 'objectively beat' any baseline on the only"
      " observables a benchmark can name; spec cannot distinguish or falsify mechanisms.")
