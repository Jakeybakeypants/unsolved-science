def torus_multiplicity(weights, target):
    return sum(weight == target for weight in weights)


def cyclic_multiplicity(weights, target, order):
    return sum((weight - target) % order == 0 for weight in weights)


def main():
    degree = 2
    weights = tuple(range(-degree, degree + 1))
    print('SO(3) degree-2 irrep restricted to SO(2) has weights', weights)
    print('order  genuine_target  false_target  exact_cyclic  exact_torus')
    for order in (5, 9, 101, 1000003):
        genuine_target = degree
        false_target = genuine_target + order
        assert torus_multiplicity(weights, genuine_target) == 1
        assert cyclic_multiplicity(weights, genuine_target, order) == 1
        cyclic = cyclic_multiplicity(weights, false_target, order)
        torus = torus_multiplicity(weights, false_target)
        assert (cyclic, torus) == (1, 0)
        print(order, genuine_target, false_target, cyclic, torus)


if __name__ == '__main__':
    main()
