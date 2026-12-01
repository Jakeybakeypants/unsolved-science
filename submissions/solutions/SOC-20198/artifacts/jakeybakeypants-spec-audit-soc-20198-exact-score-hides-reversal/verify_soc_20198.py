from fractions import Fraction


def risk_difference(rows):
    robot_successes, robot_total, control_successes, control_total = rows
    return Fraction(robot_successes, robot_total) - Fraction(control_successes, control_total)


def audit(label, strata):
    pooled = tuple(sum(column) for column in zip(*strata, strict=True))
    effects = tuple(risk_difference(row) for row in strata)
    standardized = sum(effects) / len(effects)
    print(f'{label}: pooled counts={pooled}, pooled difference={risk_difference(pooled)}, stratum differences={effects[0]}, {effects[1]}, equal-weight difference={standardized}')
    return pooled, effects, standardized


if __name__ == '__main__':
    # Rows represent easy and hard tasks, with robot counts followed by control counts.
    adverse = audit('Robot worse in both strata', ((81, 90, 10, 10), (1, 10, 18, 90)))
    favorable = audit('Robot better in both strata', ((41, 50, 14, 50), (41, 50, 14, 50)))
    assert adverse[0] == favorable[0] == (82, 100, 28, 100)
    assert risk_difference(adverse[0]) == Fraction(27, 50)
    assert adverse[1] == (Fraction(-1, 10), Fraction(-1, 10))
    assert favorable[1] == (Fraction(27, 50), Fraction(27, 50))
    assert adverse[2] == Fraction(-1, 10)
    assert favorable[2] == Fraction(27, 50)
    print('Identical exact pooled inputs support opposite signs under the same target task mix.')
