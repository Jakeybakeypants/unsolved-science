from fractions import Fraction as F

# Rows are fixed sources: measured probe, gluonic proxy, other source.
# Columns are energy eigenstates. Swapping the last two rows changes
# the dynamics relative to the fixed sources, not the source labels.
poles = (2, 3, 5)
a = (
    (F(3, 5), F(12, 25), F(16, 25)),
    (F(-4, 5), F(9, 25), F(12, 25)),
    (F(0), F(-4, 5), F(3, 5)),
)
b = (a[0], a[2], a[1])


def residues(model, source):
    return tuple(amplitude ** 2 for amplitude in model[source])


def hamiltonian(model):
    return tuple(tuple(sum(model[i][k] * poles[k] * model[j][k]
                           for k in range(3)) for j in range(3))
                 for i in range(3))


for model in (a, b):
    for i in range(3):
        for j in range(3):
            assert sum(x * y for x, y in zip(model[i], model[j])) == int(i == j)
assert hamiltonian(a) != hamiltonian(b)
probe = residues(a, 0)
assert probe == residues(b, 0)
assert all(r > 0 for r in probe)
glue_a, glue_b = residues(a, 1), residues(b, 1)
assert (glue_a[0], glue_b[0]) == (F(16, 25), F(0))
print('Identical complete measured spectral measures (pole, residue): ' +
      ', '.join(f'({p}, {r})' for p, r in zip(poles, probe)))
print(f'Measured probe residue at pole {poles[0]} in both models: {probe[0]}')
print(f'Fixed gluonic-proxy residue at the same pole: A={glue_a[0]}, B={glue_b[0]}')
print(f'Exact difference in that residue: {glue_a[0] - glue_b[0]}')
