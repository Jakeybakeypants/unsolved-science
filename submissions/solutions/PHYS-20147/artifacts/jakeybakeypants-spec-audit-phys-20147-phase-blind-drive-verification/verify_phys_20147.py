from fractions import Fraction as F


def mean_product(a, b):
    # The phase average of a Laurent polynomial in z = exp(i theta)
    # is its constant coefficient. Multiplication needs no quadrature.
    return sum((v * b.get(-k, F(0)) for k, v in a.items()), F(0))


one = {0: F(1)}
cosine = {-1: F(1, 2), 1: F(1, 2)}
results = []
for label, sign in [('O-point peaked', 1), ('X-point peaked', -1)]:
    # Same island phase reference for both profiles: O = 0, X = pi.
    # J(theta) = 1 + sign * cos(theta) / 2, in normalized current units.
    current = {0: F(1), **{k: sign * v / 2 for k, v in cosine.items()}}
    amplitude = abs(current[-1]) + abs(current[1])
    minimum = current[0] - amplitude
    maximum = current[0] + amplitude
    drive = mean_product(current, one)
    mean_square = mean_product(current, current)
    overlap = mean_product(current, cosine)
    assert minimum > 0
    results.append((drive, mean_square, minimum, maximum, overlap))
    print(f'{label}: mean={drive}, mean square={mean_square}, range=[{minimum}, {maximum}], signed helical overlap={overlap}')
    print(f'  Example exact predicates: mean >= 1: {drive >= 1}; overlap > 0: {overlap > 0}')

assert results[0][:4] == results[1][:4] == (F(1), F(9, 8), F(1, 2), F(3, 2))
assert (results[0][4], results[1][4]) == (F(1, 4), F(-1, 4))
print('Exact counterexample: identical phase-blind metrics, signed overlap gap =', results[0][4] - results[1][4])
print('These predicates illustrate the specification ambiguity; no catalog adapter was invoked.')
