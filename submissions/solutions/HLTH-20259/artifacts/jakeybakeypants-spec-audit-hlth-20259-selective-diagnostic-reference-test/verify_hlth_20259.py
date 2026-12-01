def review_record(rows):
    return tuple((screen, truth if verified else None) for screen, truth, verified in rows)


def sensitivity(rows):
    return sum(screen and truth for screen, truth, _ in rows) / sum(truth for _, truth, _ in rows)


def negative_predictive_value(rows):
    return sum(not screen and not truth for screen, truth, _ in rows) / sum(not screen for screen, _, _ in rows)


verified_rows = [(True, True, True)] * 90 + [(True, False, True)] * 10
world_a = verified_rows + [(False, True, False)] * 10 + [(False, False, False)] * 890
world_b = verified_rows + [(False, True, False)] * 810 + [(False, False, False)] * 90
record = review_record(world_a)
assert record == review_record(world_b)
confirmed = [truth for _, truth in record if truth is not None]
assert len(confirmed) == 100 and sum(confirmed) == 90
assert sensitivity(world_a) == 0.9 and sensitivity(world_b) == 0.1
assert sensitivity(world_a) >= 0.8 > sensitivity(world_b)
print('Identical review records: 1,000 screened, 100 reference-tested, all screen-positive.')
print(f'Positive predictive value in both worlds: {sum(confirmed) / len(confirmed):.1%}')
print('Illustrative sensitivity requirement: 80%')
for name, rows in [('A', world_a), ('B', world_b)]:
    print(f'World {name}: sensitivity {sensitivity(rows):.1%}, negative predictive value {negative_predictive_value(rows):.1%}')