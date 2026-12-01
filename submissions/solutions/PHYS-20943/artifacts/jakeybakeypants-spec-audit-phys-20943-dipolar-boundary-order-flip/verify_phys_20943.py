from fractions import Fraction

# Local spin axes are these integer vectors divided by sqrt(3).
axes = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))
# Pyrochlore basis in units of one quarter of the conventional cubic edge.
basis = tuple(tuple((1 - u) // 2 for u in axis) for axis in axes)

def is_fcc_translation(v):
    return all(u % 2 == 0 for u in v) and sum(v) % 4 == 0

# The inverted tetrahedron uses the same four sublattices in shifted cells.
assert all(is_fcc_translation(tuple(-2 * u for u in r)) for r in basis)

def swap_xy(v):
    return (v[1], v[0], v[2])

perm = tuple(basis.index(swap_xy(r)) for r in basis)
assert all(swap_xy(axes[i]) == axes[j] for i, j in enumerate(perm))
assert is_fcc_translation((0, 2, 2)) and is_fcc_translation((2, 0, 2))

sx = (1, 1, -1, -1)
sy = (1, -1, 1, -1)
assert sum(sx) == sum(sy) == 0
assert all(sx[i] == sy[j] for i, j in enumerate(perm))

# Both states obey two-in/two-out on both tetrahedron orientations.
# The axis swap maps the full periodic states into one another, so any
# cubic-symmetric bulk dipolar term cancels in their energy difference.
def moment_numerator(signs):
    return tuple(sum(s * u[k] for s, u in zip(signs, axes)) for k in range(3))

mx, my = moment_numerator(sx), moment_numerator(sy)
assert mx == (4, 0, 0) and my == (0, 4, 0)

# Vacuum slab: surface energy density is mu0 * M_normal squared / 2.
# Per primitive cell, in units of mu0 * mu squared / V_cell, the
# correction is m_normal squared / 6 for the integer moment above.
def slab_energy(m, normal_axis):
    return Fraction(m[normal_axis] ** 2, 6)

print('Moment vectors in units of spin moment divided by sqrt(3):', mx, my)
print('Both periodic states satisfy the ice rule; cubic bulk splitting = 0.')
for axis, name, expected in ((0, 'x', Fraction(8, 3)), (1, 'y', Fraction(-8, 3))):
    delta = slab_energy(mx, axis) - slab_energy(my, axis)
    assert delta == expected
    print(f'Vacuum slab normal {name}: (E_x - E_y) / (mu0 * mu^2 / V_cell) = {delta}')
print('Exact energy order reverses when the unspecified slab normal changes.')
