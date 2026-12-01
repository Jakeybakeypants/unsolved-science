from fractions import Fraction as Q
from math import factorial

# Audit fixture, not a claim about the source paper's equation.
# PDE: u_t + u_xxxxx + u*u_x = 0 on the unit space-time square.
grid_x = (Q(0), Q(1, 2), Q(1))
grid_t = tuple(Q(i, 4) for i in range(5))
x_star, t_star = Q(1, 4), Q(1, 2)

def spatial_jet(x):
    # Coefficients through degree five of p(x+h).
    jet = [Q(1)] + [Q(0)] * 5
    for a in grid_x:
        for _ in range(6):
            jet = [(x - a) * jet[k] + (jet[k - 1] if k else 0)
                   for k in range(6)]
    return tuple(factorial(k) * jet[k] for k in range(6))

scale = spatial_jet(x_star)[0]

def residual(x, t):
    p, px, _, _, _, pxxxxx = (v / scale for v in spatial_jet(x))
    f = 64 * t**6 * (t - t_star)
    df = 64 * (6 * t**5 * (t - t_star) + t**6)
    return df * p + f * pxxxxx + f**2 * p * px

assert all(not any(spatial_jet(x)) for x in grid_x)
# The spatial factors give homogeneous boundary traces through order five
# for every time. The time factor gives identically zero initial data.
sampled = [abs(residual(x, t)) for x in grid_x for t in grid_t]
interior = residual(x_star, t_star)
assert max(sampled) == 0 and interior == 1
print(f'Exact grid check: {len(sampled)} points, maximum absolute residual = {max(sampled)}')
print(f'Exact interior residual at x={x_star}, t={t_star}: {interior}')
print('The candidate matches the zero solution on the checked residuals and homogeneous data, but is not a solution.')
