from collections import Counter
from itertools import permutations, product


def stable_sort(records):
    return tuple(sorted(records, key=lambda record: record[1]))


def id_tiebreak_sort(records):
    return tuple(sorted(records, key=lambda record: (record[1], record[0])))


def exact_contract(records, result):
    return Counter(records) == Counter(result) and all(
        left[1] <= right[1] for left, right in zip(result, result[1:])
    )


def preserves_ties(records, result):
    return all(
        tuple(record for record in records if record[1] == priority)
        == tuple(record for record in result if record[1] == priority)
        for priority in range(4)
    )


def main():
    orders = tuple(permutations(range(4)))
    total = distinct = stable_pass = id_pass = disagreements = 0
    stable_violations = id_violations = 0
    witness = None
    for priorities in product(range(4), repeat=4):
        for order in orders:
            records = tuple((identifier, priorities[identifier]) for identifier in order)
            stable = stable_sort(records)
            by_id = id_tiebreak_sort(records)
            total += 1
            stable_pass += exact_contract(records, stable) and stable_sort(stable) == stable
            id_pass += exact_contract(records, by_id) and id_tiebreak_sort(by_id) == by_id
            stable_violations += not preserves_ties(records, stable)
            id_violations += not preserves_ties(records, by_id)
            if len(set(priorities)) == 4:
                distinct += 1
                assert stable == by_id
            if stable != by_id:
                disagreements += 1
                if witness is None:
                    witness = (records, stable, by_id)
    assert total == stable_pass == id_pass == 6144
    assert distinct == 576
    assert stable_violations == 0
    assert id_violations == disagreements == 3428
    print(f'Exact sortedness, permutation, and idempotence: stable {stable_pass}/{total}; ID tie-break {id_pass}/{total}')
    print(f'Distinct-priority inputs: identical outputs on all {distinct}')
    print(f'Full-domain disagreements: {disagreements}/{total} ({disagreements / total:.2%})')
    print(f'Stability violations: stable {stable_violations}; ID tie-break {id_violations}')
    print(f'Witness (input, stable output, ID tie-break output): {witness}')


if __name__ == '__main__':
    main()
