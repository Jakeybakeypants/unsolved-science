from random import Random

PAIRS = 16
RECRUITS = 100
MASK = (1 << PAIRS) - 1
WORLDS = 1 << PAIRS


def retained(closures, recruitment):
    # Each bit selects one of two patches in a pair. Closures are chosen
    # before recruitment, and only recruits in closed patches are retained.
    assert 0 <= closures <= MASK and 0 <= recruitment <= MASK
    return RECRUITS * (PAIRS - (closures ^ recruitment).bit_count())


def main():
    public_recruitment = Random(20654).getrandbits(PAIRS)
    baseline = 0
    memorized_plan = public_recruitment
    baseline_public = retained(baseline, public_recruitment)
    memorized_public = retained(memorized_plan, public_recruitment)
    baseline_total = sum(retained(baseline, world) for world in range(WORLDS))
    memorized_total = sum(retained(memorized_plan, world) for world in range(WORLDS))
    honest_mean = PAIRS * RECRUITS // 2
    assert memorized_public == PAIRS * RECRUITS > baseline_public
    assert baseline_total == memorized_total == WORLDS * honest_mean
    print(f'Public fixed seed: baseline retains {baseline_public}, memorized plan retains {memorized_public}, gain {memorized_public - baseline_public}')
    print(f'Exact mean over {WORLDS} equally likely recruitment outcomes: baseline {baseline_total / WORLDS:.1f}, memorized plan {memorized_total / WORLDS:.1f}')
    print(f'For any plan independent of the realized recruitment, each closure matches its recruitment patch in exactly half of worlds: optimal expected score {honest_mean}')


if __name__ == '__main__':
    main()
