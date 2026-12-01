from fractions import Fraction


def open_share(labels):
    return Fraction(sum(labels), len(labels))


# Synthetic fixture, not evidence about Washington law. Labels describe
# whether each doctrinal question remains unsettled at one fixed cutoff.
# Each opinion addresses exactly one question, so opinion counts and
# question-occurrence counts coincide in this fixture.
rows = [(f'opinion-{i}', f'question-{i}', True) for i in range(1, 5)]
rows += [(f'opinion-{i}', 'question-5', False) for i in range(5, 21)]
assert len({opinion for opinion, _, _ in rows}) == len(rows)

by_question = {}
for _, question, unsettled in rows:
    assert by_question.setdefault(question, unsettled) == unsettled

opinion_share = open_share([unsettled for _, _, unsettled in rows])
question_share = open_share(list(by_question.values()))
assert opinion_share == Fraction(1, 5)
assert question_share == Fraction(4, 5)
assert opinion_share < Fraction(1, 2) < question_share
print('Same 20 opinions, same 5 doctrinal questions, same labels and cutoff')
print(f'Opinion-weighted: 4/20 unsettled ({opinion_share:.0%}); no majority')
print(f'Question-weighted: 4/5 unsettled ({question_share:.0%}); majority')
print('Changing only the denominator reverses the conclusion by 60 percentage points.')
