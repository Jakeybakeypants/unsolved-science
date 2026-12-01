from itertools import product

# Hold the challenged act and procedural posture fixed within Art. 22.
# Both NGOs meet the purpose, activity, and territorial conditions.
profiles = [('eligible NGO', True, 3), ('young NGO', True, 1),
            ('natural person', False, 0), ('for-profit company', False, 0)]

def article_22_route(nonprofit, years):
    return nonprofit and years >= 2

rows = []
for (name, nonprofit, years), legitimate_interest in product(profiles, (False, True)):
    special = article_22_route(nonprofit, years)
    either = special or legitimate_interest
    rows.append((name, legitimate_interest, special, either))

screen = [r for r in rows if not r[1]]
assert {r[2] for r in screen} == {False, True}
assert all(r[2] == r[3] for r in screen)
flips = [r for r in rows if r[2] != r[3]]
assert len(flips) == 3
eligible = sum(r[2] for r in rows)
false_positives = len(flips)
true_negatives = len(rows) - eligible - false_positives
print(f'Restricted screen: {len(screen)}/{len(screen)} labels agree, with both classes present.')
print(f'Paired cases: {len(flips)}/{len(rows)} labels disagree ({len(flips)/len(rows):.1%}).')
print(f'Art. 22 route: {eligible}/{len(rows)} eligible; either Art. 22 or ordinary standing: {sum(r[3] for r in rows)}/{len(rows)} eligible.')
print(f'If either-ground standing is mislabeled as Art. 22 eligibility: false-positive rate {false_positives}/{false_positives + true_negatives}.')
for name, interest, special, either in flips:
    print(f'{name}: legitimate interest={interest}, Art. 22={special}, either ground={either}')
