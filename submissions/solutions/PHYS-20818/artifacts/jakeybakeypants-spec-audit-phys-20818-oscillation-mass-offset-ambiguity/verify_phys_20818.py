from fractions import Fraction as F

# Exact orthogonal three-flavor mixing matrix with all entries nonzero.
v = (1, 2, 3)
u = tuple(tuple(F(int(a == i)) - F(v[a] * v[i], 7)
                for i in range(3)) for a in range(3))
assert all(sum(u[a][i] * u[b][i] for i in range(3)) == int(a == b)
           for a in range(3) for b in range(3))

# Mass-squared spectra in units of 25 meV squared.
spectra = ((0, 3, 100), (100, 103, 200))

# Each dictionary represents one probability as a Laurent polynomial.
# If z is the unit phase for one mass-squared unit, the amplitude
# is sum_i U[b,i] U[a,i] z**s[i]. Squaring gives these coefficients.
def probability(s, a, b):
    c = [u[b][i] * u[a][i] for i in range(3)]
    p = {}
    for i in range(3):
        for j in range(3):
            k = s[i] - s[j]
            p[k] = p.get(k, F(0)) + c[i] * c[j]
    return {k: w for k, w in p.items() if w}

pairs = [(probability(spectra[0], a, b), probability(spectra[1], a, b))
         for a in range(3) for b in range(3)]
assert all(p == q for p, q in pairs)
assert all(any(k != 0 for k in p) for p, q in pairs)
coefficient_error = max(abs(p.get(k, F(0)) - q.get(k, F(0)))
                        for p, q in pairs for k in p.keys() | q.keys())
lightest_squared = [25 * min(s) for s in spectra]
beta_squared = [25 * sum(u[0][i] ** 2 * s[i] for i in range(3))
                for s in spectra]
assert lightest_squared == [0, 2500]
assert beta_squared[1] - beta_squared[0] == 2500
print('Exactly identical vacuum probability functions:', len(pairs), 'of 9')
print('Maximum exact coefficient discrepancy:', coefficient_error)
print('Lightest masses: 0 and 50 meV')
print('Effective beta mass squared in meV squared:', *beta_squared)
print('Effective beta mass-squared difference in meV squared:',
      beta_squared[1] - beta_squared[0])
