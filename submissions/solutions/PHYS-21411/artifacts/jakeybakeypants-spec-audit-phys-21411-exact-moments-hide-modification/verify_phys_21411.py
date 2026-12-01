from fractions import Fraction

A = 208
edges = (2, 3, 4, 5, 6)
pp = (150, 90, 50, 10)
scaled_pp = tuple(A * x for x in pp)
p_pb = tuple(A * x for x in (144, 108, 32, 16))


def moment(bin_yields, order):
    # The spectrum is constant within each bin, with the stated bin integral.
    return sum(
        Fraction(y * (hi ** (order + 1) - lo ** (order + 1)),
                 (hi - lo) * (order + 1))
        for lo, hi, y in zip(edges, edges[1:], bin_yields)
    )


assert all(x > y > 0 for x, y in zip(p_pb, p_pb[1:]))
for order in range(3):
    reference = moment(scaled_pp, order)
    candidate = moment(p_pb, order)
    assert candidate == reference
    print(f'Raw pT moment {order}: candidate = reference = {candidate}')

inclusive_r = Fraction(sum(p_pb), sum(scaled_pp))
ratios = tuple(Fraction(y, x) for x, y in zip(scaled_pp, p_pb))
assert inclusive_r == 1
assert ratios == (Fraction(24, 25), Fraction(6, 5), Fraction(16, 25), Fraction(8, 5))
assert max(abs(r - 1) for r in ratios) == Fraction(3, 5)
print(f'Integrated R_pPb on [2, 6] GeV: {inclusive_r}')
for lo, hi, ratio in zip(edges, edges[1:], ratios):
    print(f'Bin [{lo}, {hi}] GeV: R_pPb = {ratio}')
print('Exact aggregate agreement hides 36% suppression and 60% enhancement in separate bins.')
