from fractions import Fraction

CAPACITY = 10
INITIAL = FINAL = 0
DEMAND = (10,) * 12
ALTERNATING = (20, 0) * 6
DRY_FIRST = (0,) * 6 + (20,) * 6


def published_summary(inflow):
    return (sum(inflow), tuple(sorted(inflow)), DEMAND, CAPACITY, INITIAL, FINAL)


def annual_certificate(inflow):
    delivered = sum(DEMAND)
    spill = 0
    residual = INITIAL + sum(inflow) - delivered - spill - FINAL
    assert residual == 0 and 0 <= delivered <= sum(DEMAND)
    return residual, Fraction(delivered, sum(DEMAND))


def max_delivery(inflow):
    # Each state records the best total delivery at a given end-of-month storage.
    best = {INITIAL: 0}
    for supply, demand in zip(inflow, DEMAND, strict=True):
        next_best = {}
        for storage, served in best.items():
            available = storage + supply
            for delivered in range(min(available, demand) + 1):
                for end in range(min(CAPACITY, available - delivered) + 1):
                    # The remaining water is nonnegative spill.
                    next_best[end] = max(next_best.get(end, -1), served + delivered)
        best = next_best
    return best[FINAL]


def main():
    assert published_summary(ALTERNATING) == published_summary(DRY_FIRST)
    for label, inflow, expected in [('alternating', ALTERNATING, 120), ('dry-first', DRY_FIRST, 60)]:
        residual, certified = annual_certificate(inflow)
        delivered = max_delivery(inflow)
        assert delivered == expected
        feasible = Fraction(delivered, sum(DEMAND))
        print(f'{label}: annual balance residual={residual}; annual certificate={certified}; exact feasible delivery={delivered}/{sum(DEMAND)}; feasible service fraction={feasible}; overstatement={certified - feasible}')
    assert INITIAL + sum(DRY_FIRST[:6]) == 0
    print('Dry-first upper bound: zero water in months 1 through 6, then at most 10 units of demand per month for six months. The 60-unit bound holds even for continuous decisions.')
    print('Alternating witness: deliver 10 each month, store 10 after each wet month, and drain storage after each dry month.')
    print('This tests an aggregate interpretation of the catalog criterion, not a deployed verifier.')


if __name__ == '__main__':
    main()
