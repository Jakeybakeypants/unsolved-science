from fractions import Fraction

# Steady lossless leaky box: N = Q * tau, with normalized rigidity r.
# Write r = x**6 so that all powers below can be evaluated exactly.
models = {'A': (14, 2), 'B': (13, 3)}
target_power = 16

for label, (a, d) in models.items():
    assert a + d == target_power
    print(f'{label}: injection index={Fraction(a, 6)}, escape index={Fraction(d, 6)}, observed index={Fraction(a + d, 6)}')

print('Exact identity for all x > 0: x**(-14)*x**(-2) = x**(-13)*x**(-3) = x**(-16).')

def model_at(x, model):
    a, d = model
    q = x**(-a)
    tau = x**(-d)
    return q, tau, q * tau

for x in map(Fraction, (1, 2, 10)):
    qa, ta, na = model_at(x, models['A'])
    qb, tb, nb = model_at(x, models['B'])
    assert na == nb == x**(-target_power)
    assert qa * ta == qb * tb
    print(f'r={x**6}: common density={na}, Q_B/Q_A={qb / qa}, tau_A/tau_B={ta / tb}')

assert qb / qa == ta / tb == 10
print('At r=1000000, both exact spectrum certificates agree while the inferred source rates differ tenfold.')
