from fractions import Fraction as Q


def ricci_at_axis(r, a, b):
    # At z = r > 0, the radial and angular unit vectors are the
    # coordinate vectors of the Euclidean base. The warp is f = |z|.
    # For a unit horizontal X, Ric(X,X) = -Hess(f)(X,X)/f.
    # For the unit vector U of the one-dimensional fiber,
    # Ric(U,U) = -trace(Hess(f))/f.
    assert r > 0 and a*a + b*b == 1
    f_xx, f_xy, f_yy = Q(0), Q(0), 1/r
    horizontal = -(a*a*f_xx + 2*a*b*f_xy + b*b*f_yy)/r
    fiber = -(f_xx + f_yy)/r
    return horizontal, fiber


# F(z,t) = (z cos(t), z sin(t)) in flat C^2 induces the CR-warped
# product metric dx^2 + dy^2 + |z|^2 dt^2 on z != 0.
# Test the illustrative universal claim Ric(X,X) <= Ric(U,U).
passed = 0
for k in range(1, 65):
    angular, fiber = ricci_at_axis(Q(k), Q(0), Q(1))
    assert angular == fiber == -Q(1, k*k)
    passed += angular <= fiber
assert passed == 64

radial, fiber = ricci_at_axis(Q(1), Q(1), Q(0))
assert radial == 0 and fiber == -1 and radial - fiber == 1
print(f'Exact angular probes satisfying the claimed bound: {passed}/64')
print(f'Same tested point, r=1, with a radial unit vector: Ric(X,X)={radial}, Ric(U,U)={fiber}')
print(f'Exact violation of the claimed upper bound: {radial - fiber}')
