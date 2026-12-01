from fractions import Fraction as Q


def mul(z, w):
    a, b = z
    c, d = w
    return a*c - b*d, a*d + b*c


def norm2(z):
    return z[0]**2 + z[1]**2


N = 32
width = Q(1, 100)
baseline = Q(1, 8)
scales = (Q(3, 4), Q(-3, 4), Q(2))


def notch_product_at(x):
    z = (Q(1), Q(0))
    for k in range(1, N + 1):
        for center in (k, -k):
            d = x - center
            den = width**2 + d**2
            z = mul(z, (d**2 / den, width*d / den))
    return z


def response(x, scale):
    real, imag = notch_product_at(x)
    return baseline + scale*real, scale*imag


samples = range(1, N + 1)
errors = [norm2((r - baseline, i)) for x in samples for c in scales for r, i in [response(Q(x), c)]]
assert max(errors) == 0

x = Q(33, 2)
plus, minus, bad = (response(x, c) for c in scales)
gap2 = norm2((plus[0] - minus[0], plus[1] - minus[1]))
assert scales[:2] == (Q(3, 4), Q(-3, 4))
assert all(baseline + abs(c) == Q(7, 8) for c in scales[:2])
assert gap2 > Q(7, 5)**2
assert norm2(bad) > 1

print(f'{N} exact complex samples per model; maximum squared residual = {max(errors)}')
print('Each notch factor is contractive in the right half-plane: its denominator squared magnitude exceeds its numerator squared magnitude by width squared plus twice width times Re(s).')
print('Both passive candidates have global reflection magnitude at most 7/8.')
print(f'At in-band frequency {x}: passive pair squared separation > 49/25 (decimal display: {float(gap2):.8f})')
print('Any prediction from these samples alone has worst-case absolute error > 7/10 at that frequency.')
print(f'At the same frequency: third model squared reflection magnitude > 1 (decimal display: {float(norm2(bad)):.8f}), violating passivity.')
