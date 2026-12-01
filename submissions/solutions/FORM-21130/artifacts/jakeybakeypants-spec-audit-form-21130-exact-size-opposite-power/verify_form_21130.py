from fractions import Fraction as F

# Two-unit sequential exponential model with independent spacings.
# First spacing rate: 2 times baseline; second: stress times baseline.
# For their ratio R, integrating the conditional exponential tail gives
# P(R > c) = 2 / (2 + stress * c). The common scale cancels.
def upper_tail(stress, cutoff):
    return F(2) / (2 + stress * cutoff)


def rejection_rates(stress):
    return upper_tail(stress, F(38)), 1 - upper_tail(stress, F(2, 19))


null = rejection_rates(F(1))
faster = rejection_rates(F(19))
slower = rejection_rates(F(1, 19))
assert null == (F(1, 20), F(1, 20))
assert faster == (F(1, 362), F(1, 2))
assert slower == faster[::-1]
assert faster[1] / faster[0] == 181

print('Exact rejection probabilities: upper-tail test, lower-tail test')
for label, pair in [('Null stress 1', null), ('Faster stress 19', faster), ('Slower stress 1/19', slower)]:
    print(f'{label}: {pair[0]}, {pair[1]}')
print('Both tests have exact size 1/20 for every positive baseline rate.')
print('Changing the alternative reverses which test has 181 times the power.')
