from fractions import Fraction as F


def observables(k, alpha, beta):
    # a = alpha - i beta; S = (1 - i k a) / (1 + i k a).
    nr, ni = 1 - k * beta, -k * alpha
    dr, di = 1 + k * beta, k * alpha
    norm = dr * dr + di * di
    sr = (nr * dr + ni * di) / norm
    si = (ni * dr - nr * di) / norm
    # Cross sections are reported in units of pi / k^2.
    reaction = 1 - sr * sr - si * si
    elastic = (1 - sr) ** 2 + si * si
    total = 2 * (1 - sr)
    # f = (S - 1) / (2 i k).
    forward_real = si / (2 * k)
    forward_imag = (1 - sr) / (2 * k)
    assert 0 <= reaction <= 1
    assert elastic >= 0 and reaction + elastic == total
    assert total == 4 * k * forward_imag
    return (reaction, elastic, total), forward_real


for k in (F(1, 100), F(1, 20), F(1, 10)):
    rates_a, real_a = observables(k, F(1), F(1))
    rates_b, real_b = observables(k, F(-1), F(1))
    assert rates_a == rates_b
    assert real_a == -real_b and real_a != 0
    print(f'k={k}: identical scaled reaction, elastic, total = ' + ', '.join(map(str, rates_a)))
    print(f'  Re(f): {real_a} versus {real_b}; absolute difference = {abs(real_a - real_b)}')
    if k == F(1, 10):
        assert rates_a == (F(20, 61), F(4, 61), F(24, 61))
        assert (real_a, real_b) == (F(-50, 61), F(50, 61))

print('Identity for every real k > 0: reversing alpha conjugates S, preserving all three rates.')
print('Exact rate agreement therefore cannot identify the sign of Re(a) in this model.')
