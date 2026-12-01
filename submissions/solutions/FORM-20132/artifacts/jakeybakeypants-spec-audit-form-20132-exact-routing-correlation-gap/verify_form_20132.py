from fractions import Fraction


def link_success(failure_slot):
    return Fraction(sum(slot != failure_slot for slot in range(10)), 10)


def route_delivery(failure_slots):
    delivered = sum(
        all(slot != failure_slot for failure_slot in failure_slots)
        for slot in range(10)
    )
    return Fraction(delivered, 10)


def main():
    # Each packet uses two hops in the same slot, with no retransmissions.
    worlds = {
        'world 1': {'A': (0, 0), 'B': (0, 1)},
        'world 2': {'A': (0, 1), 'B': (0, 0)},
    }
    threshold = Fraction(81, 100)
    winners = []
    for world_name, routes in worlds.items():
        passing_routes = []
        for route_name, (first_failure, second_failure) in routes.items():
            first = link_success(first_failure)
            second = link_success(second_failure)
            product = first * second
            actual = route_delivery((first_failure, second_failure))
            assert first == second == Fraction(9, 10)
            assert product == threshold
            if actual >= threshold:
                passing_routes.append(route_name)
            print(
                f'{world_name}, route {route_name}: link marginals={first},{second}; '
                f'exact product={product}; exact delivery={actual}; '
                f'product passes={product >= threshold}; delivery passes={actual >= threshold}'
            )
        winners.append(passing_routes)
    assert winners == [['A'], ['B']]
    print('Identical link marginals and exact products certify both routes, but the true passing route reverses.')


if __name__ == '__main__':
    main()
