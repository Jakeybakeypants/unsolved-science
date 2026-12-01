from fractions import Fraction as Q


def contraction_factor(a, k):
    return abs(a - k)


def main():
    low, high = Q(1), Q(5, 2)
    bound = Q(3, 4)
    nominal_only, robust = Q(1), Q(7, 4)

    # For x_next = a*x + u and u = -k*x, the factor is |a-k|.
    # Convexity makes the larger endpoint value the exact interval maximum.
    for label, k in [('nominal-only', nominal_only), ('robust', robust)]:
        nominal = contraction_factor(low, k)
        worst = max(contraction_factor(low, k), contraction_factor(high, k))
        print(f'{label}: k={k}, nominal factor={nominal}, interval maximum={worst}')
        print(f'  exact nominal pass={nominal <= bound}, exact interval pass={worst <= bound}')
        assert nominal <= bound
        assert (worst <= bound) == (k == robust)

    steps = 20
    bad_state = (high - nominal_only) ** steps
    good_state = (high - robust) ** steps
    assert bad_state > 3000 and good_state < Q(1, 300)
    print(f'At a={high}, starting from x=1, after {steps} steps:')
    print(f'  nominal-only controller |x|={bad_state} > 3000')
    print(f'  robust controller |x|={good_state} < 1/300')
    print('This demonstrates ambiguity in the written specification, not acceptance by a live verifier.')


if __name__ == '__main__':
    main()
