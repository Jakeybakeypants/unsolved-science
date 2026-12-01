from collections import Counter
from fractions import Fraction


def screen(records):
    decision_log = tuple((record_id, eligible) for record_id, eligible, theme in records)
    themes = Counter(theme for record_id, eligible, theme in records if eligible)
    return decision_log, themes


def verify_search(world, sources):
    return screen(tuple(record for source in sources for record in world[source]))


def evaluate(world, observed):
    observed_log, observed_themes = observed
    full_log, full_themes = verify_search(world, ('primary', 'complementary'))
    included = sum(eligible for record_id, eligible in observed_log)
    total = sum(eligible for record_id, eligible in full_log)
    return Fraction(included, total), Fraction(observed_themes['administration'], included), Fraction(full_themes['administration'], total)


def main():
    primary = tuple((f'P{i:03d}', True, 'administration' if i < 16 else 'client support') for i in range(20))
    primary += tuple((f'X{i:03d}', False, 'out of scope') for i in range(10))
    additional = tuple((f'C{i:03d}', True, 'client support') for i in range(80))
    world_a = {'primary': primary, 'complementary': ()}
    world_b = {'primary': primary, 'complementary': additional}
    observed = verify_search(world_a, ('primary',))
    rerun = verify_search(world_b, ('primary',))
    assert observed == rerun
    log, themes = observed
    print(f'Identical observable artifacts: {len(log)} screening decisions, {sum(themes.values())} inclusions, theme counts {dict(themes)}')
    matched = sum(a == b for a, b in zip(log, rerun[0], strict=True))
    print(f'Exact screening-log agreement: {matched}/{len(log)}')
    a = evaluate(world_a, observed)
    b = evaluate(world_b, observed)
    full_search = verify_search(world_b, ('primary', 'complementary'))
    fixed = evaluate(world_b, full_search)
    assert a == (Fraction(1), Fraction(4, 5), Fraction(4, 5))
    assert b == (Fraction(1, 5), Fraction(4, 5), Fraction(4, 25))
    assert fixed == (Fraction(1), Fraction(4, 25), Fraction(4, 25))
    for label, (recall, reported, target) in [('World A, primary only', a), ('World B, primary only', b), ('World B, both sources', fixed)]:
        print(f'{label}: eligible-record recall {recall:.0%}; reported administration share {reported:.0%}; target-frame share {target:.0%}')
    print(f'World B omission error: {100 * float(b[1] - b[2]):.0f} percentage points; dominant theme reverses')


if __name__ == '__main__':
    main()
