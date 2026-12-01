from fractions import Fraction as F

a, b, c = F(1, 2), F(1, 4), F(1, 4)
assert a + b + c == 1

def T(x):
    # self-map of [0,1]
    return x / 2 if x <= F(7, 10) else F(1)

def gregus(x, y):
    tx, ty = T(x), T(y)
    return abs(tx - ty) <= a * abs(x - y) + b * abs(tx - x) + c * abs(ty - y)

N = 10
grid_low = [F(i, N) for i in range(0, 8)]
grid_full = [F(i, N) for i in range(0, 11)]

ok_low = all(gregus(x, y) for x in grid_low for y in grid_low)
bad = [(x, y) for x in grid_full for y in grid_full if not gregus(x, y)]

print('Exact-rational check passes on finite grid [0,7/10]:', ok_low)
print('Same Gregus-type inequality fails on [0,1] for', len(bad), 'grid pairs')
print('Example violating pair:', bad[0] if bad else None)
assert ok_low
assert len(bad) > 0
x, y = bad[0]
print('lhs =', abs(T(x) - T(y)), ' rhs =', a * abs(x - y) + b * abs(T(x) - x) + c * abs(T(y) - y))
print('CONCLUSION: a zero-approximation exact finite check can pass while the universal condition is false; the spec has no concrete target or quantifier domain.')
