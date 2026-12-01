from fractions import Fraction
from itertools import permutations


def edit_distance(reference, hypothesis):
    previous = list(range(len(hypothesis) + 1))
    for index, expected in enumerate(reference, start=1):
        current = [index]
        for column, observed in enumerate(hypothesis, start=1):
            current.append(min(
                previous[column] + 1,
                current[-1] + 1,
                previous[column - 1] + (expected != observed),
            ))
        previous = current
    return previous[-1]


def words(transcript):
    return tuple(word for speaker, word in transcript)


def speaker_costs(reference, hypothesis):
    labels = ('A', 'B')
    reference_streams = {
        label: tuple(word for speaker, word in reference if speaker == label)
        for label in labels
    }
    hypothesis_streams = {
        label: tuple(word for speaker, word in hypothesis if speaker == label)
        for label in labels
    }
    return tuple(
        sum(edit_distance(reference_streams[left], hypothesis_streams[right])
            for left, right in zip(labels, assignment))
        for assignment in permutations(labels)
    )


def main():
    reference = (
        ('A', 'red'), ('B', 'cat'), ('A', 'blue'), ('B', 'dog'),
        ('A', 'green'), ('B', 'fox'), ('A', 'yellow'), ('B', 'owl'),
    )
    swap = {'A': 'B', 'B': 'A'}
    globally_relabeled = tuple((swap[speaker], word) for speaker, word in reference)
    halfway_swap = reference[:4] + globally_relabeled[4:]
    expected = (
        ('faithful', reference, (0, 8)),
        ('global relabel', globally_relabeled, (8, 0)),
        ('mid-meeting swap', halfway_swap, (4, 4)),
    )
    for name, hypothesis, expected_costs in expected:
        count = len(reference)
        pooled_wer = Fraction(edit_distance(words(reference), words(hypothesis)), count)
        costs = speaker_costs(reference, hypothesis)
        meeting_wer = Fraction(min(costs), count)
        reset_wer = Fraction(
            min(speaker_costs(reference[:4], hypothesis[:4]))
            + min(speaker_costs(reference[4:], hypothesis[4:])), count
        )
        assert pooled_wer == reset_wer == 0
        assert costs == expected_costs
        print(f'{name}: pooled WER={pooled_wer}, per-half remapped WER={reset_wer}, '
              f'meeting-level speaker WER={meeting_wer}, '
              f'identity/swap edit counts={costs}, reference words={count}')
    assert Fraction(min(speaker_costs(reference, halfway_swap)), len(reference)) == Fraction(1, 2)


if __name__ == '__main__':
    main()
