from fractions import Fraction as Q
from math import prod

nodes = tuple(Q(i, 4) for i in range(5))
tolerance = Q(1, 1000)

def reference(x):
    return x

def candidate(x):
    return x + prod(x - node for node in nodes)

sample_errors = tuple(abs(candidate(x) - reference(x)) for x in nodes)
assert sample_errors == (0,) * len(nodes)

# Group the endpoint factors as x*(x-1). On the unit interval this
# factor has magnitude at most 1/4 and its derivative at most 1.
# The remaining factors have magnitudes at most 3/4, 1/2, and 3/4.
a, b, c = Q(3, 4), Q(1, 2), Q(3, 4)
derivative_error_bound = a*b*c + Q(1, 4)*(a*b + a*c + b*c)
min_slope = 1 - derivative_error_bound
assert min_slope == Q(25, 64) and min_slope > 0
assert candidate(Q(0)) == 0 and candidate(Q(1)) == 1

x = Q(1, 8)
assert x not in nodes
error = abs(candidate(x) - reference(x))
assert error == Q(105, 32768) and error > 3*tolerance
print(f'Exact checkpoint matches: {len(nodes)}/{len(nodes)}; maximum checkpoint error: {max(sample_errors)}')
print(f'Candidate is strictly increasing and maps [0, 1] onto [0, 1]; derivative lower bound: {min_slope}')
print(f'At untested input {x}: reference={reference(x)}, candidate={candidate(x)}, error={error}')
print(f'Uniform tolerance: {tolerance}; violation factor: {error/tolerance}')
