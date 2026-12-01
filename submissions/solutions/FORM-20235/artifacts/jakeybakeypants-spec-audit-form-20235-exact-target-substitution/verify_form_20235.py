from collections import Counter
from itertools import combinations


def main():
    keys = tuple(range(8))
    left_selected = {0, 1, 2, 3}
    exact_local_passes = 0
    constant_join_passes = 0
    join_counts = Counter()

    for selected in combinations(keys, 4):
        right_selected = set(selected)
        left = {key: int(key in left_selected) for key in keys}
        right = {key: int(key in right_selected) for key in keys}

        # These table-level counts are exact for every input in the family.
        reported_local_counts = (4, 4)
        reference_local_counts = (sum(left.values()), sum(right.values()))
        exact_local_passes += int(reported_local_counts == reference_local_counts)

        # Join on the unique key and count rows with both flags set to one.
        reference_join_count = sum(left[key] * right[key] for key in left.keys() & right.keys())
        join_counts[reference_join_count] += 1
        constant_join_passes += int(reference_join_count == 2)

    cases = sum(join_counts.values())
    assert cases == exact_local_passes == 70
    assert dict(join_counts) == {0: 1, 1: 16, 2: 36, 3: 16, 4: 1}
    assert constant_join_passes == 36
    print(f'Exact local count certificate passes {exact_local_passes}/{cases} inputs.')
    print(f'With the same certified counts (4, 4), join counts span {min(join_counts)} to {max(join_counts)}.')
    print(f'Join-count frequencies: {dict(sorted(join_counts.items()))}')
    print(f'The best constant join answer is correct on {constant_join_passes}/{cases} inputs and wrong on {cases - constant_join_passes}.')


if __name__ == '__main__':
    main()
