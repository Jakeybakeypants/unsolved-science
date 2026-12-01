from fractions import Fraction


def growth_speed(undercooling, interface, transport, transport_scale=1):
    return undercooling / (interface + transport_scale * transport)


def main():
    # Illustrative linear response in normalized units.
    # Each model has positive interfacial and heat-transport resistance.
    interface_limited = (Fraction(9, 10), Fraction(1, 10))
    transport_limited = (Fraction(1, 10), Fraction(9, 10))
    undercoolings = [Fraction(i, 100) for i in range(1, 101)]
    baseline = [growth_speed(value, *interface_limited) for value in undercoolings]
    alternative = [growth_speed(value, *transport_limited) for value in undercoolings]
    max_difference = max(abs(a - b) for a, b in zip(baseline, alternative))
    assert max_difference == 0

    # Double only the heat-transport resistance at fixed undercooling.
    undercooling = Fraction(1)
    first = growth_speed(undercooling, *interface_limited, transport_scale=2)
    second = growth_speed(undercooling, *transport_limited, transport_scale=2)
    ratio = first / second
    assert ratio == Fraction(19, 11)

    print(f'Baseline sweep: {len(baseline)} points, maximum speed difference = {max_difference}')
    print('Baseline interfacial share of total resistance: 90% versus 10%')
    print(f'After doubling transport resistance: speeds = {first} versus {second}')
    print(f'First predicted speed exceeds the second by {float(100 * (ratio - 1)):.2f}%')


if __name__ == '__main__':
    main()
