from itertools import product
from math import factorial, prod


def defect(f, x, y):
    return f(x + y) + f(x - y) - 2 * f(x) - f(y) - f(-y)


def exact_mixed(t):
    return t + t * t


pairs = list(product(range(-4, 5), repeat=2))
observed = {t for x, y in pairs for t in (x + y, x - y, x, y, -y)}


def impostor(t):
    return exact_mixed(t) + prod(t - r for r in observed)


assert all(exact_mixed(t) == impostor(t) for t in observed)
assert all(defect(exact_mixed, x, y) == defect(impostor, x, y) == 0 for x, y in pairs)
print(f'{len(pairs)} exact residuals are zero for both functions; all raw values agree at {len(observed)} arguments.')

witness = max(observed)
gap = defect(impostor, witness, 1)
assert defect(exact_mixed, witness, 1) == 0
assert gap == factorial(len(observed))
print(f'At (x, y) = ({witness}, 1), the true solution has residual 0 and the impostor has residual {gap}.')

previous = 0
for x in (8, 16, 32, 64):
    residual = abs(defect(impostor, x, 1))
    lower_bound = (residual + 5) // 6
    assert lower_bound > previous
    previous = lower_bound
    print(f'x={x}: absolute residual={residual}; integer ceiling of the uniform error lower bound against any exact solution={lower_bound}')

n = len(observed)
print(f'The residual at y=1 is a polynomial of degree {n - 2} with leading coefficient {n * (n - 1)}.')
print('It is unbounded, so the residual inequality rules out every finite uniform error bound.')
