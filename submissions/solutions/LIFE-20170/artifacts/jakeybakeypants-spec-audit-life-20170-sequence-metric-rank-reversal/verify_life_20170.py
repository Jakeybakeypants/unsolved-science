def edit_distance(left, right):
    previous = list(range(len(right) + 1))
    for i, left_base in enumerate(left, 1):
        current = [i]
        for j, right_base in enumerate(right, 1):
            current.append(min(previous[j] + 1, current[-1] + 1, previous[j - 1] + (left_base != right_base)))
        previous = current
    return previous[-1]


def measure(reference, candidate):
    assert len(reference) == len(candidate)
    matches = sum(a == b for a, b in zip(reference, candidate))
    edits = edit_distance(reference, candidate)
    return matches, edits


def main():
    reference = 'AC' * 100
    shifted = reference[1:] + reference[0]
    substituted = reference[:-20] + 'G' * 20
    length = len(reference)
    shifted_matches, shifted_edits = measure(reference, shifted)
    substituted_matches, substituted_edits = measure(reference, substituted)
    assert (shifted_matches, shifted_edits) == (0, 2)
    assert (substituted_matches, substituted_edits) == (180, 20)
    assert shifted_matches < substituted_matches and shifted_edits < substituted_edits
    for label, matches, edits in [('shifted', shifted_matches, shifted_edits), ('substituted', substituted_matches, substituted_edits)]:
        identity = matches / length
        similarity = 1 - edits / length
        print(f'{label}: positional identity {identity:.1%}, edit similarity {similarity:.1%}, edit distance {edits}')
    print('Positional identity ranks substituted first by 90 percentage points.')
    print('Global edit similarity ranks shifted first by 9 percentage points.')


if __name__ == '__main__':
    main()
