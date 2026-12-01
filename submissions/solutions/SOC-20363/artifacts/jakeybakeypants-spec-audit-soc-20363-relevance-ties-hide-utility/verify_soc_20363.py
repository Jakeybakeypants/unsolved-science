from math import isclose, log2


def ndcg_at_two(ranking, grades):
    def dcg(values):
        return sum((2 ** grade - 1) / log2(rank + 2)
                   for rank, grade in enumerate(values[:2]))

    return dcg([grades[item] for item in ranking]) / dcg(
        sorted(grades.values(), reverse=True))


def main():
    # Each synthetic query has two topically relevant clips and one distractor.
    # The first clip is captioned. The second has an audio description.
    grades = {'captioned': 2, 'described': 2, 'distractor': 0}
    caption_first = ('captioned', 'described', 'distractor')
    description_first = ('described', 'captioned', 'distractor')

    # Users inspect only the first result. Success requires the requested aid.
    tasks = ['captioned'] * 80 + ['described'] * 20
    scores = []
    for name, ranking in [('caption-first', caption_first),
                          ('description-first', description_first)]:
        relevance = ndcg_at_two(ranking, grades)
        caption_success = sum(ranking[0] == task for task in tasks[:80]) / 80
        description_success = sum(ranking[0] == task for task in tasks[80:]) / 20
        pooled_success = sum(ranking[0] == task for task in tasks) / len(tasks)
        scores.append((relevance, caption_success, description_success, pooled_success))
        print(f'{name}: nDCG@2={relevance:.3f}, caption-task success={caption_success:.0%}, '
              f'audio-description-task success={description_success:.0%}, '
              f'pooled success={pooled_success:.0%}')

    first, second = scores
    assert first == (1.0, 1.0, 0.0, 0.8)
    assert second == (1.0, 0.0, 1.0, 0.2)
    assert isclose(first[3] - second[3], 0.60)
    print('Both systems attain ideal topical nDCG on every query.')
    print('Switching to caption-first gains 60 percentage points overall and loses '
          '100 percentage points for audio-description tasks.')


if __name__ == '__main__':
    main()
