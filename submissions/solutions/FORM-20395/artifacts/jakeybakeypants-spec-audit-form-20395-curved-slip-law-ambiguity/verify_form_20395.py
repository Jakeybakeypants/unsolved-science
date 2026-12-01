from fractions import Fraction

A = ((0, -1, 0), (1, 0, 0), (0, 0, 0))
I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
H = ((1, 0, 0), (0, 1, 0), (0, 0, 0))
Z = ((0, 0, 0), (0, 0, 0), (0, 0, 0))

def transpose(M):
    return tuple(zip(*M))

def add(M, N):
    return tuple(tuple(a + b for a, b in zip(row, other)) for row, other in zip(M, N))

def scale(c, M):
    return tuple(tuple(c * a for a in row) for row in M)

def multiply(M, N):
    return tuple(tuple(sum(a * b for a, b in zip(row, col)) for col in transpose(N)) for row in M)

def curl_cross_normal(M):
    # Matrix mapping x to curl(M x) cross x.
    a = M[2][1] - M[1][2]
    b = M[0][2] - M[2][0]
    c = M[1][0] - M[0][1]
    return ((0, -c, b), (c, 0, -a), (-b, a, 0))

def sphere_mean_squared(M):
    # On the unit sphere the normalized second-moment matrix is I/3.
    return Fraction(sum(a * a for row in M for a in row), 3)

# u=A x and p=x^T H x/2 are stationary. The affine u has zero Laplacian.
# Skew symmetry gives zero divergence and x dot u=0 on the sphere.
S = add(A, transpose(A))
assert S == Z
bulk = add(multiply(A, A), H)
assert bulk == Z

# For v=f(|x|^2) A x the divergence is also zero by skew symmetry.
# On the unit sphere the tangential stress residual is 2 D(v)n,
# represented by f(1) S + 2 f'(1) A. The curl residual is
# f(1) curl(A x) cross x + 2 f'(1) A x by the product rule.
results = []
for name, f, df in [('rigid rotation', 1, 0), ('vorticity-slip datum', 1, -1)]:
    correction = scale(2 * df, A)
    traction = add(scale(f, S), correction)
    vorticity = add(scale(f, curl_cross_normal(A)), correction)
    result = (sphere_mean_squared(traction), sphere_mean_squared(vorticity))
    results.append(result)
    print(f'{name}: mean squared tangential stress = {result[0]}, mean squared curl-cross-normal = {result[1]}')
assert results == [(0, Fraction(8, 3)), (Fraction(8, 3), 0)]
print('Rigid rotation: exact bulk Navier-Stokes residual is identically zero for every viscosity.')
print('The two slip laws admit different smooth tangent data on the same unit ball.')
