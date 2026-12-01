from fractions import Fraction
from itertools import combinations


def enthalpy(atoms, energy_offset, reference_volume, pressure):
    # Minimize E(V) + P*V for E(V) = energy_offset + 2*(V - reference_volume)**2/atoms.
    volume = reference_volume - pressure * atoms / 4
    assert volume > 0
    energy = energy_offset + 2 * (volume - reference_volume) ** 2 / atoms
    return energy + pressure * volume


def audit(oxide_offset):
    pressure = Fraction(2)
    xe = enthalpy(1, 0, 3, pressure)
    o = enthalpy(1, 0, 3, pressure)
    xeo = enthalpy(2, 0, 5, pressure)
    xeo2 = enthalpy(3, oxide_offset, 9, pressure)
    formation = xeo - xe - o

    # Enumerate competing tie lines at the XeO oxygen atomic fraction.
    competitors = [(Fraction(0), xe), (Fraction(2, 3), xeo2 / 3), (Fraction(1), o)]
    target = Fraction(1, 2)
    tie_lines = []
    for (left_x, left_h), (right_x, right_h) in combinations(competitors, 2):
        if left_x <= target <= right_x:
            right_weight = (target - left_x) / (right_x - left_x)
            tie_lines.append((1 - right_weight) * left_h + right_weight * right_h)
    signed_gap = xeo - 2 * min(tie_lines)
    reaction_change = xe + xeo2 - 2 * xeo
    assert signed_gap == min(-formation, reaction_change / 2) * -1
    return formation, signed_gap, reaction_change


def main():
    stable = audit(-2)
    unstable = audit(-6)
    assert stable == (-2, -1, 2)
    assert unstable == (-2, 1, -2)
    for label, (formation, gap, reaction) in [('A', stable), ('B', unstable)]:
        hull_distance = max(0, gap)
        print(f'Model {label}: elemental formation enthalpy = {formation}, signed gap to best competing mixture = {gap}, hull distance = {hull_distance}, decomposition enthalpy for 2 XeO = {reaction}')
    print('The exact elemental check passes both models. The hull check rejects model B.')
    print('Synthetic thermodynamic models in consistent arbitrary units.')


if __name__ == '__main__':
    main()
