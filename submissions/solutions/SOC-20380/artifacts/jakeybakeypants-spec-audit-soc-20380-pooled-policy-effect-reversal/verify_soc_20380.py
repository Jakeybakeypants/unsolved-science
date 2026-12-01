from fractions import Fraction

# Synthetic policy programs grouped by pre-intervention capacity.
# Each arm gives the number meeting a fixed milestone and the total.
strata = {
    'High capacity': ((90, 100), (19, 20)),
    'Low capacity': ((4, 20), (25, 100)),
}


def rate_difference(foresight, comparison):
    return Fraction(*foresight) - Fraction(*comparison)


def main():
    pooled_foresight = tuple(map(sum, zip(*(arms[0] for arms in strata.values()))))
    pooled_comparison = tuple(map(sum, zip(*(arms[1] for arms in strata.values()))))
    pooled = rate_difference(pooled_foresight, pooled_comparison)
    within = {name: rate_difference(*arms) for name, arms in strata.items()}
    standardized = sum(within.values()) / len(within)

    assert pooled == Fraction(5, 12)
    assert all(effect == Fraction(-1, 20) for effect in within.values())
    assert standardized == Fraction(-1, 20)

    print(f'Pooled milestone rate difference: {float(100 * pooled):+.2f} percentage points')
    for name, effect in within.items():
        print(f'{name}: {float(100 * effect):+.2f} percentage points')
    print(f'Capacity-standardized difference: {float(100 * standardized):+.2f} percentage points')
    print('The pooled and standardized screens give opposite signs on the same records.')


if __name__ == '__main__':
    main()
