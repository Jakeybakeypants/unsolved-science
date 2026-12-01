from collections import Counter
from fractions import Fraction
from itertools import product


def transcript_counts(expose_identity, include_context):
    counts = [Counter(), Counter()]
    for identity, context, private_coin in product(range(2), repeat=3):
        transcript = identity ^ context if expose_identity else private_coin
        observation = (context, transcript) if include_context else (transcript,)
        counts[identity][observation] += 1
    return counts


def privacy_metrics(counts):
    first, second = counts
    observations = first.keys() | second.keys()
    total = sum(first.values()) + sum(second.values())
    assert 2 * sum(first.values()) == total
    distance = Fraction(sum(abs(first[o] - second[o]) for o in observations), total)
    guess_rate = Fraction(sum(max(first[o], second[o]) for o in observations), total)
    return distance, guess_rate


def main():
    independent_pooled = transcript_counts(False, False)
    disclosure_pooled = transcript_counts(True, False)
    assert independent_pooled == disclosure_pooled == [Counter({(0,): 2, (1,): 2})] * 2

    for name, expose_identity, expected_visible in (
        ('Independent transcript', False, (0, Fraction(1, 2))),
        ('Disclosing transcript', True, (1, 1)),
    ):
        pooled = privacy_metrics(transcript_counts(expose_identity, False))
        visible = privacy_metrics(transcript_counts(expose_identity, True))
        assert pooled == (0, Fraction(1, 2))
        assert visible == expected_visible
        print(f'{name}: pooled TV={pooled[0]}, pooled guessing success={pooled[1]}')
        print(f'{name}: context-visible TV={visible[0]}, context-visible guessing success={visible[1]}')


if __name__ == '__main__':
    main()
