from fractions import Fraction as F


def hamiltonian(g):
    # Energy units are MeV. Both basis states belong to the same symmetry sector.
    return tuple(tuple(-4 * int(i == j) - 4 * g[i] * g[j] for j in range(2)) for i in range(2))


def matvec(h, v):
    return tuple(sum(row[j] * v[j] for j in range(2)) for row in h)


def audit(label, g):
    h = hamiltonian(g)
    trace = h[0][0] + h[1][1]
    det = h[0][0] * h[1][1] - h[0][1] * h[1][0]
    assert h[0][1] == h[1][0] != 0
    assert sum(x * x for x in g) == 1
    assert matvec(h, g) == tuple(-8 * x for x in g)
    # Exact characteristic polynomial for the reference levels -8 and -4.
    score = abs(trace + 12) + abs(det - 32)
    assert score == 0
    # The same fixed cluster projector diag(1, 0) is used for both models.
    weight = g[0] ** 2
    majority = weight > F(1, 2)
    print(f'{label}: spectrum = (-8, -4) MeV; exact spectral score = {score}; cluster weight = {weight}; majority cluster = {majority}')
    return h, weight, majority


a, wa, ma = audit('Model A', (F(12, 13), F(5, 13)))
b, wb, mb = audit('Model B', (F(5, 13), F(12, 13)))
assert a != b and a[0][1] == b[0][1]
assert ma and not mb
assert wa - wb == F(119, 169)
print(f'Identical full spectra and identical nonzero mixing, but cluster weights differ by {wa - wb}.')
