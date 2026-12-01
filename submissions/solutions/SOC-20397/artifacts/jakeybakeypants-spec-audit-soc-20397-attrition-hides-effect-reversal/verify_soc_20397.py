from random import Random


def trial(seed, missing_treated, missing_control):
    rng = Random(seed)
    records = []
    effect_sum = 0
    for pair in range(100):
        observed = pair < 80
        offset = pair % 5 - 2
        control = 55 + offset if observed else missing_control
        treated = 65 + offset if observed else missing_treated
        treated_member = rng.randrange(2)
        for member in range(2):
            arm = int(member == treated_member)
            score = (treated if arm else control) if observed else None
            records.append((pair, member, arm, score))
            effect_sum += treated - control
    return records, effect_sum / len(records)


for seed in (20397, 20398):
    records_a, effect_a = trial(seed, 80, 20)
    records_b, effect_b = trial(seed, 20, 80)
    assert records_a == records_b
    control = [score for _, _, arm, score in records_a if arm == 0 and score is not None]
    treated = [score for _, _, arm, score in records_a if arm == 1 and score is not None]
    assert len(treated) == len(control) == 80
    complete_case = sum(treated) / 80 - sum(control) / 80
    observed_sum_gap = sum(treated) - sum(control)
    lower = (observed_sum_gap - 20 * 100) / 100
    upper = (observed_sum_gap + 20 * 100) / 100
    assert complete_case == 10
    assert (effect_a, effect_b) == (20, -4)
    assert trial(seed, 0, 100) == (records_a, lower)
    assert trial(seed, 100, 0) == (records_a, upper)
    print(f'Randomization {seed}: all 200 reviewable records identical; 80 of 100 scores observed in each arm')
    print(f'Complete-case difference: {complete_case:+g} points; true cohort ATE: {effect_a:+g} vs {effect_b:+g} points')
    print(f'Sharp cohort ATE bounds in this paired construction: [{lower:+g}, {upper:+g}] points')
