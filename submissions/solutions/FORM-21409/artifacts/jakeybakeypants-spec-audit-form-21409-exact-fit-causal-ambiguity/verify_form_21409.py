from fractions import Fraction as F


def audit(success):
    # H is an unobserved baseline stratum. T is campaign participation.
    # success[h][t] is the success probability under intervention T=t.
    observed = {(t, y): F(0) for t in (0, 1) for y in (0, 1)}
    intervention = [F(0), F(0)]
    for h, p_join in enumerate((F(1, 4), F(3, 4))):
        for t, p_t in enumerate((1 - p_join, p_join)):
            p_y = success[h][t]
            intervention[t] += F(1, 2) * p_y
            observed[t, 0] += F(1, 2) * p_t * (1 - p_y)
            observed[t, 1] += F(1, 2) * p_t * p_y
    return observed, intervention[1] - intervention[0]


positive, effect_positive = audit(((F(3, 10), F(3, 5)), (F(3, 10), F(3, 5))))
negative, effect_negative = audit(((F(1, 10), F(0)), (F(9, 10), F(4, 5))))
expected = {(0, 0): F(7, 20), (0, 1): F(3, 20), (1, 0): F(1, 5), (1, 1): F(3, 10)}
assert positive == negative == expected
risk = [positive[t, 1] / (positive[t, 0] + positive[t, 1]) for t in (0, 1)]
assert risk[1] - risk[0] == F(3, 10)
assert (effect_positive, effect_negative) == (F(3, 10), F(-1, 10))
print('Shared observable joint distribution P(T, Y):', {k: str(v) for k, v in positive.items()})
print('Maximum absolute cell difference:', max(abs(positive[k] - negative[k]) for k in expected))
print('Observed success gap:', risk[1] - risk[0])
print('True average causal effects:', effect_positive, 'and', effect_negative)
print('The two causal effects have opposite signs despite an exact fit to every observable cell.')
