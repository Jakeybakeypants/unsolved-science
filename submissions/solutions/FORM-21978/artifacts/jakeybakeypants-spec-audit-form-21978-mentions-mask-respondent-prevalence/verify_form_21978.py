from collections import Counter
from fractions import Fraction


def pooled_counts(responses):
    return Counter(mention for response in responses for mention in response)


def respondent_prevalence(responses, topic):
    return Fraction(sum(topic in response for response in responses), len(responses))


def main():
    concentrated_teaching = [('teaching',) * 9] + [('support',) + ('other',) * 8] * 9
    distributed_teaching = [('support',) * 9] + [('teaching',) + ('other',) * 8] * 9

    expected_counts = Counter(teaching=9, support=9, other=72)
    assert pooled_counts(concentrated_teaching) == pooled_counts(distributed_teaching) == expected_counts
    assert [len(response) for response in concentrated_teaching] == [len(response) for response in distributed_teaching] == [9] * 10

    exact_teaching_share = Fraction(expected_counts['teaching'], expected_counts.total())
    first = tuple(respondent_prevalence(concentrated_teaching, topic) for topic in ('teaching', 'support'))
    second = tuple(respondent_prevalence(distributed_teaching, topic) for topic in ('teaching', 'support'))
    assert exact_teaching_share == Fraction(1, 10)
    assert first == (Fraction(1, 10), Fraction(9, 10))
    assert second == first[::-1]
    error_points = 100 * abs(exact_teaching_share - second[0])
    assert error_points == 80

    print('Both corpora have 10 responses of 9 mentions each and identical pooled counts:', dict(expected_counts))
    print(f'Exact pooled share of teaching mentions in both corpora: {100 * exact_teaching_share}%')
    print(f'Corpus 1 respondent prevalence: teaching {100 * first[0]}%, support {100 * first[1]}%')
    print(f'Corpus 2 respondent prevalence: teaching {100 * second[0]}%, support {100 * second[1]}%')
    print(f'Reusing the exact mention share as teaching respondent prevalence in corpus 2 gives an error of {error_points} percentage points.')


if __name__ == '__main__':
    main()
