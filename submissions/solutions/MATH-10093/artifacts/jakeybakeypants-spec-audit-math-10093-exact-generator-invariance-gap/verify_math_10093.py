from fractions import Fraction as Q


def mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3))
                       for j in range(3)) for i in range(3))


def det(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    return a * (e*i - f*h) - b * (d*i - f*g) + c * (d*h - e*g)


def p(t):
    return t**3 - 3*t + 1


def square_bounds(lo, hi):
    assert hi <= 0 or lo >= 0
    return min(lo*lo, hi*hi), max(lo*lo, hi*hi)


def sign_relative_to_one(lo, hi):
    if hi < 1:
        return -1
    assert lo > 1
    return 1


I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
C = ((0, 0, -1), (1, 0, 3), (0, 1, 0))
U = mm(C, C)
C3 = mm(U, C)
assert all(C3[i][j] - 3*C[i][j] + I[i][j] == 0
           for i in range(3) for j in range(3))
W = tuple(tuple(U[i][j] - 2*I[i][j] for j in range(3)) for i in range(3))
V = mm(W, W)
assert det(U) == det(V) == 1 and mm(U, V) == mm(V, U)

# The three disjoint rational intervals isolate the three real roots.
intervals = ((Q(-2), Q(-7, 4)), (Q(0), Q(1, 2)), (Q(3, 2), Q(8, 5)))
signs_u, signs_v = [], []
for lo, hi in intervals:
    assert p(lo)*p(hi) < 0
    a, b = square_bounds(lo, hi)
    signs_u.append(sign_relative_to_one(a, b))
    signs_v.append(sign_relative_to_one(*square_bounds(a - 2, b - 2)))
assert signs_u == [1, -1, 1] and signs_v == [1, 1, -1]

# For every root r, the row (1,r,r^2) times C is r times that row.
# The matrix of these rows is invertible by the Vandermonde determinant.
# Scale it to determinant one, calling the result B. Then D_U B = B U
# and D_V B = B V, where the positive diagonals have entries r^2 and
# (r^2-2)^2 respectively. Both diagonals fix x = B Z^3.
# Their log vectors are independent: the first signs agree, the second differ.
print('Verified generator determinants:', det(U), det(V))
print('Independent generator log sign vectors:', signs_u, signs_v)
print('Point mass at x: TV distance after every integer generator word = 0')

# If D fixes x, B inverse times D times B must be an integer matrix,
# so D must have integral trace. Test a positive determinant-one diagonal.
D = (Q(2), Q(1, 2), Q(1))
assert D[0]*D[1]*D[2] == 1
trace = sum(D)
assert trace == Q(7, 2) and trace.denominator != 1
print('Full-action witness diag(2, 1/2, 1): trace =', trace)
print('It moves x; TV distance between the two distinct point masses = 1')
