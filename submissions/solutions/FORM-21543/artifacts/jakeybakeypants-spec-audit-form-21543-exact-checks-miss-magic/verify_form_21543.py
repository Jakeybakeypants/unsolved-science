def audit(label, roots):
    grid = tuple(tuple(root * root for root in row) for row in roots)
    row_sums = tuple(map(sum, grid))
    col_sums = tuple(map(sum, zip(*grid)))
    diagonals = (sum(grid[i][i] for i in range(3)), sum(grid[i][2 - i] for i in range(3)))
    target = row_sums[0]
    matched = sum(total == target for total in row_sums + col_sums + diagonals)
    distinct = len({value for row in grid for value in row})
    assert all(root > 0 for row in roots for root in row)
    accepted = matched == 8 and distinct == 9
    print(f'{label}: target={target}, rows={row_sums}, columns={col_sums}, diagonals={diagonals}')
    print(f'  exact line matches={matched}/8, distinct squares={distinct}/9, full predicate={accepted}')
    return matched, distinct, diagonals[0] - target, accepted


def main():
    missing_diagonal = audit('Distinct squares with one bad diagonal', ((127, 46, 58), (2, 113, 94), (74, 82, 97)))
    repeated_entries = audit('Eight equal line sums with repeated squares', ((1, 7, 5), (7, 5, 1), (5, 1, 7)))
    assert missing_diagonal == (7, 9, 16698, False)
    assert repeated_entries == (8, 3, 0, False)
    print('Omitting either the second diagonal check or the distinctness check admits a false witness under exact integer arithmetic.')


if __name__ == '__main__':
    main()
