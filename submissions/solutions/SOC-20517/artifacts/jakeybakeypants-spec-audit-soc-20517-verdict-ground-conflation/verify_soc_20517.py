from math import comb

CONVICTED = 'convicted'
EXCLUDED = 'criminality exclusion established'
UNPROVEN = 'no conviction because proof is insufficient'


def verdict(ground):
    return ground == CONVICTED


def accuracy(reference, predictions):
    return sum(a == b for a, b in zip(reference, predictions)) / len(reference)


def main():
    # Synthetic adjudicated cases, not claims about any jurisdiction.
    # The proof-insufficient cases do not establish a substantive exclusion.
    grounds = (CONVICTED, EXCLUDED, UNPROVEN) * 40
    swap = {CONVICTED: CONVICTED, EXCLUDED: UNPROVEN, UNPROVEN: EXCLUDED}
    correct = grounds
    swapped = tuple(swap[ground] for ground in grounds)
    verdicts = tuple(map(verdict, grounds))
    for name, predictions in [('ground-correct', correct), ('ground-swapped', swapped)]:
        projected = tuple(map(verdict, predictions))
        assert projected == verdicts
        nonconvicted = [i for i, convicted in enumerate(verdicts) if not convicted]
        ground_accuracy = accuracy([grounds[i] for i in nonconvicted], [predictions[i] for i in nonconvicted])
        true_positives = sum(a == b == EXCLUDED for a, b in zip(grounds, predictions))
        exclusion_recall = true_positives / grounds.count(EXCLUDED)
        print(f'{name}: verdict accuracy {accuracy(verdicts, projected):.1%}; nonconviction ground accuracy {ground_accuracy:.1%}; exclusion recall {exclusion_recall:.1%}')
    assert accuracy(grounds, swapped) == 1 / 3
    assert correct.count(EXCLUDED) == swapped.count(EXCLUDED) == 40
    print(f'Even with the correct exclusion count of 40, the 80 nonconvictions admit {comb(80, 40):,} assignments of the two grounds with identical verdicts.')


if __name__ == '__main__':
    main()
