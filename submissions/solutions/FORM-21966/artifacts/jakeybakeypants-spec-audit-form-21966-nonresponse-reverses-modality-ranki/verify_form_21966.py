from fractions import Fraction


def score(rows):
    correct = sum(answer == party for party, answer in rows)
    answered = sum(answer is not None for _, answer in rows)
    return Fraction(correct, answered), Fraction(correct, len(rows))


def complete(rows, missing_correct):
    return [(party, answer if answer is not None else
             (party if missing_correct else 1 - party))
            for party, answer in rows]


text = []
voice = []
for party in (0, 1):
    text.extend((party, party if i < 85 else 1 - party) for i in range(100))
    voice.extend((party, party if i < 57 else 1 - party if i < 60 else None)
                 for i in range(100))

text_answered, text_assigned = score(text)
voice_answered, voice_assigned = score(voice)
low, high = (score(complete(voice, flag))[0] for flag in (False, True))
assert (text_answered, text_assigned) == (Fraction(85, 100),) * 2
assert (voice_answered, voice_assigned) == (Fraction(95, 100), Fraction(57, 100))
assert low == voice_assigned < text_answered < high == Fraction(97, 100)
for label, v, t in [('Agreement among respondents', voice_answered, text_answered),
                    ('Correct answers per assignment', voice_assigned, text_assigned),
                    ('Full-cohort agreement if missing answers are wrong', low, text_answered),
                    ('Full-cohort agreement if missing answers are correct', high, text_answered)]:
    print(f'{label}: voice {float(v):.0%}, text {float(t):.0%}, voice minus text {float(100 * (v - t)):+.0f} pp')
print('Both completions preserve every observed answer and every external criterion label.')
