import math

# ASTR-10080 asks whether a variable-speed-of-light (VSL) model is 'more appropriate' than
# inflation, but the spec fixes no c(t), no dimensionless observable, and no acceptance test.
# The natural exact test is the horizon criterion: comoving horizon chi = int c(t)/a(t) dt
# must diverge as t->0. Radiation era: a = t^(1/2). Pure-stdlib implementation.

def simpson(f, a, b, n=4000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3.0

print('=== 1. Horizon criterion is passed by a free exponent beta in c = c0 * t^-beta ===')
print('chi(eps) = int_eps^1 t^-(beta+1/2) dt, computed in u = ln t; diverging <=> beta >= 1/2')
ok_all = True
for beta in [0.0, 0.25, 0.49, 0.5, 0.75, 1.0]:
    p = beta + 0.5
    vals = [simpson(lambda u: math.exp((1.0 - p) * u), math.log(e), 0.0) for e in (1e-4, 1e-150, 1e-300)]
    diverges = (vals[2] - vals[1]) > 0.5 * vals[1]
    analytic = p >= 1.0
    ok_all = ok_all and (diverges == analytic)
    print('beta=%4.2f chi(1e-4)=%.4g chi(1e-150)=%.4g chi(1e-300)=%.4g -> horizon problem solved: %s (analytic: %s)'
          % (beta, vals[0], vals[1], vals[2], diverges, analytic))
print('numeric test agrees with analytic criterion for all beta:', ok_all)
print('Every beta >= 1/2 passes: an unbounded one-parameter family the spec does not exclude.\n')

print('=== 2. ANY target horizon history is fitted exactly by choosing c(t) = a(t) * dchi/dt ===')
N = 20000
t0, t1 = 1e-3, 1.0
h = (t1 - t0) / N
ts = [t0 + i * h for i in range(N + 1)]

def target(t):
    return 50.0 * math.tanh(3.0 * t) + 7.0 * t * t  # arbitrary, physically meaningless

def dtarget(t):
    return 150.0 / math.cosh(3.0 * t) ** 2 + 14.0 * t

c_vals = []
chi_model = target(ts[0])
max_err = 0.0
prev_integrand = None
for i, t in enumerate(ts):
    a = math.sqrt(t)
    c = a * dtarget(t)          # reverse-engineered 'VSL law'
    c_vals.append(c)
    integrand = c / a           # what the horizon integral sees
    if prev_integrand is not None:
        chi_model += 0.5 * (integrand + prev_integrand) * h
    prev_integrand = integrand
    max_err = max(max_err, abs(chi_model - target(t)))
print('max |chi_model - chi_target| = %.3e (trapezoid discretisation only); c(t) range = [%.3g, %.3g]'
      % (max_err, min(c_vals), max(c_vals)))
print('Any desired horizon history is reproduced by some c(t): the criterion has no discriminating power.\n')

print('=== 3. VSL is a clock redefinition of constant-c dynamics (change of variables) ===')
beta = 0.25
c0 = 1.0
ta = 1e-3
M = 100000
# VSL: chi = int c(t)/a(t) dt, c = c0 t^-beta, a = sqrt(t)
ht = (1.0 - ta) / M
chi_vsl = 0.0
for i in range(M):
    t = ta + (i + 0.5) * ht
    chi_vsl += (c0 * t ** (-beta)) / math.sqrt(t) * ht
# Redefined clock dtau = (c/c0) dt  =>  tau = t^(1-beta)/(1-beta); constant-c horizon in tau
k = 1.0 - beta
tau_a, tau_b = ta ** k / k, 1.0 / k
htau = (tau_b - tau_a) / M
chi_const = 0.0
for i in range(M):
    tau = tau_a + (i + 0.5) * htau
    t = (k * tau) ** (1.0 / k)
    chi_const += c0 / math.sqrt(t) * htau
analytic = 4.0 * (1.0 - ta ** 0.25)
print('chi_vsl = %.6f  chi_const_c_in_new_clock = %.6f  analytic = %.6f' % (chi_vsl, chi_const, analytic))
print('relative difference VSL vs constant-c(new clock) = %.2e' % (abs(chi_vsl - chi_const) / chi_vsl))
print('Same observable, two "different theories": the spec never names the dimensionless quantity (e.g. alpha)')
print('that must vary, so equivalence under unit/clock changes cannot be ruled out.\n')

print('CONCLUSION: the statement is a comparative opinion question ("more appropriate"); tier1_formal /')
print('exact_numeric_verifier with zero approximation cannot test it, and any exact numeric check of')
print('horizon/flatness can be passed by tuning an unconstrained c(t) -> reward-hackable / non-discriminating.')
