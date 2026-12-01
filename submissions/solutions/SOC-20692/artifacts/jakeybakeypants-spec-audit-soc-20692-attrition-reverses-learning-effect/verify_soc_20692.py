from random import Random

N_PAIRS = 1000
N_MEASURED = 600


def trial(missing_control_passes, missing_offer_passes):
    rng = Random(20692)
    public = []
    full_passes = [0, 0]
    population_effect_sum = 0
    for pair in range(N_PAIRS):
        measured = pair < N_MEASURED
        if measured:
            outcomes = (int(pair < 300), int(pair < 420))
        else:
            j = pair - N_MEASURED
            outcomes = (int(j < missing_control_passes), int(j < missing_offer_passes))
        # Both members have the specified potential outcomes. Randomize one offer per pair.
        offered_member = rng.randrange(2)
        for member in range(2):
            arm = int(member == offered_member)
            full_passes[arm] += outcomes[arm]
            population_effect_sum += outcomes[1] - outcomes[0]
            public.append((pair, member, arm, outcomes[arm] if measured else None))
    return public, tuple(full_passes), population_effect_sum / (2 * N_PAIRS)


def main():
    public_a, full_a, effect_a = trial(300, 100)
    public_b, full_b, effect_b = trial(100, 300)
    assert public_a == public_b
    observed = [[y for _, _, arm, y in public_a if arm == a and y is not None] for a in (0, 1)]
    measured = [len(group) for group in observed]
    passes = [sum(group) for group in observed]
    missing = [N_PAIRS - count for count in measured]
    complete_case = passes[1] / measured[1] - passes[0] / measured[0]
    lower = (passes[1] - passes[0] - missing[0]) / N_PAIRS
    upper = (passes[1] + missing[1] - passes[0]) / N_PAIRS
    public_low, _, effect_low = trial(400, 0)
    public_high, _, effect_high = trial(0, 400)
    assert public_low == public_high == public_a
    assert (effect_low, effect_high) == (lower, upper)
    assert (effect_a, effect_b) == (-0.08, 0.32)
    print(f'Identical reviewer-visible records: {len(public_a)} randomized learners')
    print(f'Control: {passes[0]}/{measured[0]} pass; offer: {passes[1]}/{measured[1]} pass; {missing[0]} missing per arm')
    print(f'Complete-case difference: {100 * complete_case:+.1f} percentage points')
    print(f'World A full pass counts (control, offer): {full_a}; true offer effect: {100 * effect_a:+.1f} points')
    print(f'World B full pass counts (control, offer): {full_b}; true offer effect: {100 * effect_b:+.1f} points')
    print(f'Attainable bounds in this construction: [{100 * lower:+.1f}, {100 * upper:+.1f}] points')


if __name__ == '__main__':
    main()
