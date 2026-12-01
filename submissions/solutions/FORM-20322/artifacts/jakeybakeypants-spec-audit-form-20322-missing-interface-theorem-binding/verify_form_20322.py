from fractions import Fraction as Q

# A term (l, k, a) denotes a * r**k * H_l in three dimensions.
# H_0 = 1 and H_2 = x*x - y*y are homogeneous harmonic polynomials.
# On the unit sphere, its trace and outward radial derivative have
# coefficients a and a*(k+l) in the basis (H_0, H_2).
# In the bulk, its Laplacian is a*k*(k+2*l+1)*r**(k-2)*H_l.

def laplacian(terms):
    result = {}
    for l, k, a in terms:
        key = (l, k - 2)
        result[key] = result.get(key, Q(0)) + a*k*(k + 2*l + 1)
    return {key: value for key, value in result.items() if value}


def boundary(terms, derivative=False):
    return tuple(sum((a*(k+l if derivative else 1) for j, k, a in terms if j == l), Q(0)) for l in (0, 2))


def report(label, inside, outside):
    assert all(k >= 0 and k % 2 == 0 for l, k, a in inside)
    assert all(k+l < 0 for l, k, a in outside)
    assert laplacian(inside) == {(0, 0): Q(1)}
    assert laplacian(outside) == {}
    assert boundary(inside) == boundary(outside)
    # Both derivatives use the radial direction pointing out of the ball.
    jump = tuple(b-a for a, b in zip(boundary(inside, True), boundary(outside, True)))
    print(f'{label}: both bulk residuals = 0, trace residual = 0, exterior decays')
    print(f'  surface-source coefficients (1, x*x-y*y): {tuple(map(str, jump))}')
    print(f'  surface-source density at (1,0,0): {sum(jump)}')
    return jump


inside = [(0, 0, Q(-1, 2)), (0, 2, Q(1, 6))]
outside = [(0, -1, Q(-1, 3))]
assert report('Source-only solution', inside, outside) == (0, 0)
assert report('Spurious quadrupole', inside + [(2, 0, Q(1))], outside + [(2, -5, Q(1))]) == (0, -5)
print('Exact bulk and trace identities do not certify the distributional inclusion equation.')
