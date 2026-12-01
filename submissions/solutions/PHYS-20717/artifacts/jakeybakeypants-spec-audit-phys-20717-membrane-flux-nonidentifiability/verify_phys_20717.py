from fractions import Fraction as Q


def steady_state(diffusivities, left, right):
    # Each layer has unit thickness. Enforce continuity of flux and concentration.
    first, second = diffusivities
    flux = (left - right) / (1 / first + 1 / second)
    interface = left - flux / first
    assert (left - interface) * first == flux
    assert (interface - right) * second == flux
    # Integrate the piecewise linear concentration across the two layers.
    inventory = (left + 2 * interface + right) / 2
    return flux, interface, inventory


def main():
    models = {
        'slow layer first': (Q(1), Q(3)),
        'fast layer first': (Q(3), Q(1)),
        'homogeneous membrane': (Q(3, 2), Q(3, 2)),
    }
    # This coefficient determines the entire steady boundary-to-flux map.
    conductances = {name: 1 / (1 / a + 1 / b) for name, (a, b) in models.items()}
    assert set(conductances.values()) == {Q(3, 4)}
    print('All three models give J = (3/4) * (left - right) for every boundary pair.')
    results = {name: steady_state(pair, Q(1), Q(0)) for name, pair in models.items()}
    for name, (flux, interface, inventory) in results.items():
        print(f'{name}: flux={flux}, interface concentration={interface}, inventory={inventory}')
    slow = results['slow layer first']
    fast = results['fast layer first']
    assert set(results.values()) == {(Q(3, 4), Q(1, 4), Q(3, 4)), (Q(3, 4), Q(3, 4), Q(5, 4)), (Q(3, 4), Q(1, 2), Q(1))}
    assert fast[1] / slow[1] == 3
    assert fast[2] - slow[2] == Q(1, 2)
    print('Identical exact flux maps permit a threefold difference in interface concentration and an inventory difference of 1/2.')


if __name__ == '__main__':
    main()
