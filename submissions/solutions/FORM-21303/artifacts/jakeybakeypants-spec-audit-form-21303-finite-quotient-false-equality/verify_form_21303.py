from math import lcm


def power_class(exponent, index, period):
    if exponent < index:
        return exponent
    return index + (exponent - index) % period


def main():
    for bound, prime in ((8, 11), (16, 17), (32, 37), (64, 67)):
        step = lcm(*range(1, bound + 1))
        checked = 0
        mismatches = 0
        for index in range(1, bound + 1):
            for period in range(1, bound - index + 2):
                # A generated cyclic subsemigroup has index + period - 1 elements.
                # At this size, step is a valid representative for x^omega.
                left = power_class(step, index, period)
                right = power_class(2 * step, index, period)
                mismatches += int(left != right)
                checked += 1
        assert checked == bound * (bound + 1) // 2
        assert mismatches == 0
        assert prime > bound and all(prime % k for k in range(2, prime))
        # In the witness group, compute x^omega afresh from its period.
        omega_exponent = lcm(step, prime)
        left_residue = omega_exponent % prime
        right_residue = (omega_exponent + step) % prime
        assert left_residue == 0 and right_residue != 0
        print(f'Bound {bound}: {mismatches} mismatches across all {checked} cyclic types; C_{prime} separates residues {left_residue} and {right_residue}')

    types = [(i, p) for i in range(1, 65) for p in range(1, 66 - i)]
    passed = sum(power_class(64, i, p) == power_class(65, i, p) for i, p in types if p == 1)
    assert passed == 64
    assert power_class(64, 1, 2) != power_class(65, 1, 2)
    print('Scope control: x^omega = x^(omega+1) passes all 64 aperiodic cyclic types up to size 64 but fails in C_2')


if __name__ == '__main__':
    main()
