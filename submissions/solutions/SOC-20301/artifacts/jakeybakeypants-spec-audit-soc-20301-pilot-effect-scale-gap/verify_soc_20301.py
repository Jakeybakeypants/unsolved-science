from fractions import Fraction

PILOT_SIZE = 100
TARGET_SIZE = 1000


def evaluate(eligible, capacity):
    served = min(eligible, capacity)
    unserved = eligible - served
    # Each ten-person block has two successes without service and five with it.
    assert served % 10 == unserved % 10 == 0
    control_successes = 2 * (eligible // 10)
    offer_successes = 5 * (served // 10) + 2 * (unserved // 10)
    effect = Fraction(offer_successes - control_successes, eligible)
    return served, control_successes, offer_successes, effect


def main():
    expandable_pilot = evaluate(PILOT_SIZE, PILOT_SIZE)
    capped_pilot = evaluate(PILOT_SIZE, PILOT_SIZE)
    expandable_target = evaluate(TARGET_SIZE, TARGET_SIZE)
    capped_target = evaluate(TARGET_SIZE, PILOT_SIZE)
    assert expandable_pilot == capped_pilot == (100, 20, 50, Fraction(3, 10))
    assert expandable_target == (1000, 200, 500, Fraction(3, 10))
    assert capped_target == (100, 200, 230, Fraction(3, 100))
    pilot_projection = expandable_pilot[3]
    target_gap = expandable_target[3] - capped_target[3]
    assert target_gap == Fraction(27, 100)
    assert pilot_projection / capped_target[3] == 10
    print('Identical pilot in both scenarios: 50/100 successes with rollout, 20/100 without')
    for label, result in [('Expandable capacity', expandable_target), ('Capped capacity', capped_target)]:
        served, control, rollout, effect = result
        print(f'{label}: served {served}/{TARGET_SIZE}; successes {rollout} vs {control}; population effect {100 * float(effect):.1f} pp')
    print(f'Target effect gap: {100 * float(target_gap):.1f} pp')
    print(f'Pilot-only projection overstates the capped target effect by {float(pilot_projection / capped_target[3]):.0f}x')


main()
