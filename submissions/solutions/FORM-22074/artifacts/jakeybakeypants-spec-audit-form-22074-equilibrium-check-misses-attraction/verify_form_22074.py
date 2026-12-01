from fractions import Fraction


def vector_field(a, b):
    net_flux = a * b - b * b
    return -net_flux, net_flux


for total in (Fraction(1), Fraction(2)):
    equilibrium = (total / 2, total / 2)
    boundary = (total, Fraction(0))
    positive_initial = (3 * total / 4, total / 4)
    forward_flux = equilibrium[0] * equilibrium[1]
    reverse_flux = equilibrium[1] ** 2
    residual = sum(abs(value) for value in vector_field(*equilibrium))
    gap = sum(abs(x - y) for x, y in zip(boundary, equilibrium))
    initial_b_growth = vector_field(*positive_initial)[1]
    assert sum(equilibrium) == sum(boundary) == sum(positive_initial) == total
    assert forward_flux == reverse_flux > 0 and residual == 0
    assert vector_field(*boundary) == (0, 0) and gap == total
    assert initial_b_growth == total ** 2 / 8
    print(f'total={total}, exact complex-balance residual={abs(forward_flux - reverse_flux)}, exact equilibrium residual={residual}')
    print(f'  Positive initial B growth={initial_b_growth}; stationary boundary trajectory has L1 distance={gap} from the positive equilibrium for every t >= 0')

assert vector_field(Fraction(1, 2), Fraction(1, 2)) == (0, 0)
assert vector_field(Fraction(1), Fraction(1)) == (0, 0)
print('The two positive equilibria are distinct and belong to distinct conserved-total classes.')
