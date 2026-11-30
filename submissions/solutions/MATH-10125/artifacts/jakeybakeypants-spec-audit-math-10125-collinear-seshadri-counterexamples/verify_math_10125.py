from fractions import Fraction


def main():
    print('X = P^2 over C, L = O(1), and p_i = [1:i:0].')
    print('The line z = 0 has L-degree 1 and multiplicity 1 at each of the r distinct points.')
    print('r | Seshadri upper bound | claimed value | claimed / upper bound')
    for k in (2, 3, 10, 100, 1000, 1000000):
        r = k * k
        upper_bound = Fraction(1, r)
        claimed = Fraction(1, k)
        ratio = claimed / upper_bound
        assert upper_bound < claimed and ratio == k
        print(f'{r} | {upper_bound} | {claimed} | {ratio}')
    print('For every integer k >= 2, k^2 > k, so 1/k^2 < 1/k. The counterexamples occur for arbitrarily large r.')


if __name__ == '__main__':
    main()
