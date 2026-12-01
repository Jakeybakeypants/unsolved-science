from collections import Counter, defaultdict
from math import comb


def make_corpus(a_mentions):
    # Each row is a distinct, correctly coded passage in a synthetic interview.
    return [(person, passage, 'A' if person < 2 else 'B')
            for person in range(12)
            for passage in range(a_mentions if person < 2 else 1)]


def summarize(rows):
    assert len({(person, passage) for person, passage, _ in rows}) == len(rows)
    passages = Counter(theme for _, _, theme in rows)
    themes_by_person = defaultdict(set)
    for person, _, theme in rows:
        themes_by_person[person].add(theme)
    people = Counter(theme for themes in themes_by_person.values() for theme in themes)
    return passages, people, dict(themes_by_person)


def fair_coin_upper_tail(wins, total):
    return sum(comb(total, misses) for misses in range(total - wins + 1)) / (2 ** total)


baseline_passages, baseline_people, baseline_support = summarize(make_corpus(1))
assert baseline_passages == baseline_people == Counter(A=2, B=10)
for mentions in (1, 50, 200):
    passages, people, support = summarize(make_corpus(mentions))
    assert support == baseline_support and people == baseline_people
    passage_winner = passages.most_common(1)[0][0]
    person_winner = people.most_common(1)[0][0]
    print(f'{mentions:3} A passages per A participant: A is '
          f'{passages["A"]}/{sum(passages.values())} of passages '
          f'but {people["A"]}/{len(support)} of participants; '
          f'passage winner={passage_winner}, participant winner={person_winner}')
    if mentions > 1:
        assert passage_winner == 'A' and person_winner == 'B'
        naive_p = fair_coin_upper_tail(passages['A'], sum(passages.values()))
        assert naive_p < 1e-10
        print(f'  Illustrative p-value if passages are wrongly treated as independent: {naive_p:.3g}')
print('Proof: within-participant repetition reverses the passage ranking without changing any participant-level evidence.')
