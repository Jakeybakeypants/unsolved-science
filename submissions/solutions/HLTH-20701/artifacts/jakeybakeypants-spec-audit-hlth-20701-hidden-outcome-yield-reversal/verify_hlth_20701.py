from random import Random

CAPACITY = 1000
BASELINE = 'A'
CANDIDATE = 'B'


def make_world(a_cases, b_cases):
    rows = []
    strata = (
        ('A', 1000, 200, 16, a_cases),
        ('B', 1000, 200, 32, b_cases),
        ('Other', 8000, 1600, 96, 480),
    )
    for group, size, verified, verified_cases, total_cases in strata:
        hidden_cases = total_cases - verified_cases
        assert 0 <= hidden_cases <= size - verified
        rows.extend((group, 1, 1) for _ in range(verified_cases))
        rows.extend((group, 0, 0) for _ in range(verified - verified_cases))
        rows.extend((group, None, 1) for _ in range(hidden_cases))
        rows.extend((group, None, 0) for _ in range(size - verified - hidden_cases))
    Random(20701).shuffle(rows)
    return rows


def counts(rows, policy):
    referred = [(recorded, truth) for group, recorded, truth in rows if group == policy]
    assert len(referred) == CAPACITY
    visible = [recorded for recorded, _ in referred if recorded is not None]
    return sum(visible), len(visible), sum(truth for _, truth in referred)


def main():
    worlds = [make_world(40, 80), make_world(80, 40)]
    observed = [[(group, recorded) for group, recorded, _ in world] for world in worlds]
    assert observed[0] == observed[1]
    assert len(observed[0]) == 10000
    assert all(sum(truth for _, _, truth in world) == 600 for world in worlds)
    print('Identical recorded cohorts: 10000 people; both worlds have true prevalence 6%.')
    print('Both policies fill the same 1000 referral slots.')
    for number, world in enumerate(worlds, 1):
        a_pos, a_tested, a_true = counts(world, BASELINE)
        b_pos, b_tested, b_true = counts(world, CANDIDATE)
        assert (a_pos, a_tested, b_pos, b_tested) == (16, 200, 32, 200)
        assert b_true - a_true == (40 if number == 1 else -40)
        print(f'World {number}: recorded positivity among worked-up referrals, baseline {a_pos}/{a_tested}, candidate {b_pos}/{b_tested}.')
        print(f'  True cases among {CAPACITY} referrals: baseline {a_true}, candidate {b_true}, difference {b_true - a_true:+d}.')
    print('The observed score favors the candidate by 8 percentage points in both worlds, but the true yield difference reverses from +4 to -4 percentage points.')


if __name__ == '__main__':
    main()
