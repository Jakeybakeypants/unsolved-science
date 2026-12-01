from fractions import Fraction


def audit_prefix(n):
    indices = range(1, n + 1)
    diagonal = tuple(Fraction(1, k) for k in indices)
    inverse = tuple(Fraction(k) for k in indices)
    assert all(a * b == b * a == 1 for a, b in zip(diagonal, inverse))
    assert all(a * (-1) == (-1) * a for a in diagonal + inverse)
    target_norm_sq = sum(a * a for a in diagonal)
    tail_bound = sum(Fraction(1, k - 1) - Fraction(1, k) for k in range(2, n + 1))
    assert tail_bound == 1 - Fraction(1, n)
    assert target_norm_sq <= 1 + tail_bound < 2
    preimage = tuple(b * y for b, y in zip(inverse, diagonal))
    assert all(x == 1 for x in preimage)
    preimage_norm_sq = sum(x * x for x in preimage)
    assert preimage_norm_sq == n
    print(f'N={n}: exact inverse and equivariance checks PASS; target norm squared < 2; forced preimage norm squared = {preimage_norm_sq}')


for n in (1, 8, 64, 512):
    audit_prefix(n)

print('For every N, the diagonal entries 1/k and k multiply to one, so increasing the prefix size never detects the defect.')
print('For k >= 2, 1/k^2 <= 1/(k-1) - 1/k. Thus y_k = 1/k belongs to l2 by telescoping.')
print('Any preimage of y must satisfy x_k = k*y_k = 1 for every k. Its prefix squared norms equal N and are unbounded.')
print('Conclusion: the bounded equivariant map D(x)_k = x_k/k on l2 is not surjective, even though every finite restriction is an exact equivariant isomorphism.')
