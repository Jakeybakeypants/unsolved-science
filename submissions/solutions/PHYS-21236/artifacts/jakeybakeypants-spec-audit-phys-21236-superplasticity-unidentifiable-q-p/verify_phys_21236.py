import math

R = 8.314462618


def ln_rate(lnA, Q, n, p, sigma, T, d):
    # Generic superplastic constitutive law: rate = A * sigma^n * d^-p * exp(-Q/RT), n = 1/m
    return lnA + n * math.log(sigma) - p * math.log(d) - Q / (R * T)


def rank(rows, tol=1e-9):
    m = [r[:] for r in rows]
    rk = 0
    ncols = len(m[0])
    for c in range(ncols):
        piv = None
        best = tol
        for i in range(rk, len(m)):
            if abs(m[i][c]) > best:
                best = abs(m[i][c])
                piv = i
        if piv is None:
            continue
        m[rk], m[piv] = m[piv], m[rk]
        for i in range(rk + 1, len(m)):
            f = m[i][c] / m[rk][c]
            for j in range(c, ncols):
                m[i][j] -= f * m[rk][j]
        rk += 1
    return rk


def jac_row(sigma, T, d):
    # derivatives of ln(rate) wrt (lnA, Q, n, p)
    return [1.0, -1.0 / (R * T), math.log(sigma), -math.log(d)]


# ---- Part 1: single-temperature, single-grain-size test matrix ----
T0, d0 = 800.0, 5.0e-6
sigmas = [5.0, 10.0, 20.0, 40.0, 80.0]  # MPa
setA = dict(lnA=math.log(1.0e4), Q=120e3, n=2.0, p=2.0)
Q2, p2 = 310e3, 0.3
lnA2 = setA['lnA'] - setA['Q'] / (R * T0) + Q2 / (R * T0) - (setA['p'] - p2) * math.log(d0)
setB = dict(lnA=lnA2, Q=Q2, n=2.0, p=p2)

max_rel = 0.0
for s in sigmas:
    ra = math.exp(ln_rate(setA['lnA'], setA['Q'], setA['n'], setA['p'], s, T0, d0))
    rb = math.exp(ln_rate(setB['lnA'], setB['Q'], setB['n'], setB['p'], s, T0, d0))
    max_rel = max(max_rel, abs(ra - rb) / ra)
print('PART 1: narrow design (one T, one grain size)')
print('  param set A: Q=%.0f J/mol p=%.2f' % (setA['Q'], setA['p']))
print('  param set B: Q=%.0f J/mol p=%.2f' % (setB['Q'], setB['p']))
print('  max relative rate difference over data = %.3e' % max_rel)
assert max_rel < 1e-9
rk1 = rank([jac_row(s, T0, d0) for s in sigmas])
print('  Jacobian rank for (lnA,Q,n,p) = %d of 4' % rk1)
assert rk1 == 2

# ---- Part 2: a design varying T and d separates them ----
Ts = [700.0, 800.0, 900.0]
ds = [2e-6, 5e-6, 10e-6]
big = 0.0
for T in Ts:
    for d in ds:
        la = ln_rate(setA['lnA'], setA['Q'], setA['n'], setA['p'], 20.0, T, d)
        lb = ln_rate(setB['lnA'], setB['Q'], setB['n'], setB['p'], 20.0, T, d)
        big = max(big, abs(la - lb))
rk2 = rank([jac_row(s, T, d) for s in sigmas for T in Ts for d in ds])
print('PART 2: full design, max |delta ln rate| = %.3f (factor %.1fx), Jacobian rank = %d' % (big, math.exp(big), rk2))
assert rk2 == 4 and big > 1.0

# ---- Part 3: conflated observables, apparent activation energy ----
m_true, Q_true, lnA0, p0 = 0.5, 200e3, math.log(1e6), 2.0
d = 5e-6
T1, T2 = 800.0, 850.0


def rate(sig, T):
    return math.exp(ln_rate(lnA0, Q_true, 1.0 / m_true, p0, sig, T, d))


def sigma_at(rt, T):
    # invert the law for stress at constant strain rate
    return math.exp(m_true * (math.log(rt) - lnA0 + p0 * math.log(d) + Q_true / (R * T)))


invdiff = 1.0 / T1 - 1.0 / T2
Q_const_stress = -R * (math.log(rate(30.0, T1)) - math.log(rate(30.0, T2))) / (-invdiff) * -1.0
Q_const_stress = R * (math.log(rate(30.0, T1)) - math.log(rate(30.0, T2))) / (1.0 / T2 - 1.0 / T1) * -1.0
rt = 1e-3
Q_const_rate = R * (math.log(sigma_at(rt, T1)) - math.log(sigma_at(rt, T2))) / (1.0 / T1 - 1.0 / T2) * -1.0
Q_const_rate = abs(Q_const_rate)
Q_const_stress = abs(Q_const_stress)
print('PART 3: same material, true Q = %.0f J/mol, m = %.2f' % (Q_true, m_true))
print('  Q_app at constant stress      = %.0f J/mol' % Q_const_stress)
print('  Q_app at constant strain rate = %.0f J/mol (= m*Q)' % Q_const_rate)
print('  ratio = %.3f' % (Q_const_rate / Q_const_stress))
assert abs(Q_const_stress - Q_true) / Q_true < 1e-6
assert abs(Q_const_rate - m_true * Q_true) / Q_true < 1e-6

print('CONCLUSION: PHYS-21236 has no fixed observable, parameter set or numeric tolerance.')
print('Two physically different fits (Q 120 vs 310 kJ/mol) reproduce one dataset to ~1e-16,')
print('and apparent Q differs by 2x depending on test mode. Any peer review criterion accepts both.')
