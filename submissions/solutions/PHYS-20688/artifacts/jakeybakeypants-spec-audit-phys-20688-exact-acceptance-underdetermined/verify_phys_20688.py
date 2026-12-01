from fractions import Fraction as F


def gain(a, k):
    return a - k


def nominal_accepts(k, a_nominal):
    return abs(gain(a_nominal, k)) < 1


def robust_accepts(k, a_low, a_high):
    # The absolute value of an affine function attains a maximum at an endpoint.
    return max(abs(gain(a_low, k)), abs(gain(a_high, k))) < 1


def main():
    a_low, a_high, a_nominal = F(1), F(2), F(1)
    candidate, robust_candidate = F(1, 2), F(3, 2)
    nominal_result = nominal_accepts(candidate, a_nominal)
    robust_result = robust_accepts(candidate, a_low, a_high)
    nominal_gain = gain(a_nominal, candidate)
    witness_gain = gain(a_high, candidate)
    nominal_x20 = nominal_gain ** 20
    witness_x20 = witness_gain ** 20
    assert nominal_result and not robust_result
    assert nominal_gain == F(1, 2) and witness_gain == F(3, 2)
    assert nominal_x20 == F(1, 1048576) and witness_x20 > 3000
    assert robust_accepts(robust_candidate, a_low, a_high)
    print('Illustrative exact predicates, not an invocation of a catalog verifier')
    print(f'Same plant x[t+1] = (a-k)x[t], same submitted k = {candidate}')
    print(f'Nominal at a={a_nominal}: accepts={nominal_result}, multiplier={nominal_gain}, x[20]={nominal_x20} from x[0]=1')
    print(f'Robust over a in [{a_low}, {a_high}]: accepts={robust_result}, witness a={a_high}, multiplier={witness_gain}, x[20]={witness_x20} from x[0]=1')
    print(f'Robust predicate is feasible: k={robust_candidate} has worst-case multiplier magnitude 1/2')


if __name__ == '__main__':
    main()
