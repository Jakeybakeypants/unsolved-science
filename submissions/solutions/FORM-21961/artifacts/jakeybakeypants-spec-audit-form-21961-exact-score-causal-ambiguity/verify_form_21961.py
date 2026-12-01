from fractions import Fraction


def observed_records(world):
    return tuple((assigned, (y0, y1)[assigned]) for assigned, y0, y1 in world)


def observed_gap(records):
    treated = [score for assigned, score in records if assigned == 1]
    controls = [score for assigned, score in records if assigned == 0]
    return Fraction(sum(treated), len(treated)) - Fraction(sum(controls), len(controls))


def average_effect(world):
    return Fraction(sum(y1 - y0 for _, y0, y1 in world), len(world))


def main():
    records = tuple([(1, 1)] * 6 + [(1, 0)] * 2 + [(0, 1)] * 2 + [(0, 0)] * 6)
    lower_world = tuple((assigned, 1, score) if assigned else (assigned, score, 0) for assigned, score in records)
    upper_world = tuple((assigned, 0, score) if assigned else (assigned, score, 1) for assigned, score in records)
    assert observed_records(lower_world) == observed_records(upper_world) == records
    gap = observed_gap(records)
    lower = average_effect(lower_world)
    upper = average_effect(upper_world)
    assert (gap, lower, upper) == (Fraction(1, 2), Fraction(-1, 4), Fraction(3, 4))
    print(f'Identical observed records across both worlds: {len(records)} learners')
    print(f'Exact observed robotics-minus-control score gap: {gap}')
    print(f'Sharp bounds on the finite-cohort average causal effect: [{lower}, {upper}]')
    print(f'Causal effect differs by {upper - lower} across observationally identical worlds and reverses sign.')


if __name__ == "__main__":
    main()
