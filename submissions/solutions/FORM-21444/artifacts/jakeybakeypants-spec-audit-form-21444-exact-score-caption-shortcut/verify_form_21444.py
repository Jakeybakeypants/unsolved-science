def make_rows(first_asset, modes):
    rows = []
    for asset in range(first_asset, first_asset + 64):
        reference = ('Oslo', 'Rome')[asset % 2]
        other = ('Rome', 'Oslo')[asset % 2]
        for claim, label in ((reference, 0), (other, 1)):
            for mode in modes:
                prefix = ('Photo', 'Image')[label ^ mode]
                rows.append((asset, reference, claim, prefix, label))
    return rows


def context_rule(row):
    return int(row[1] != row[2])


def prefix_rule(row):
    return int(row[3] == 'Image')


def audit(name, rows, expected_shortcut):
    n = len(rows)
    labels = [row[4] for row in rows]
    context = [context_rule(row) for row in rows]
    shortcut = [prefix_rule(row) for row in rows]
    assert sum(labels) * 2 == n
    correct_context = sum(a == b for a, b in zip(context, labels))
    correct_shortcut = sum(a == b for a, b in zip(shortcut, labels))
    assert correct_context == n
    assert correct_shortcut == expected_shortcut
    if expected_shortcut == n:
        assert context == shortcut
    print(f'{name}: positives={sum(labels)}/{n}; context={correct_context}/{n}; prefix-only={correct_shortcut}/{n}')


def main():
    public = make_rows(0, (0,))
    heldout = make_rows(64, (0, 1))
    assert {row[0] for row in public}.isdisjoint(row[0] for row in heldout)
    reversed_style = [row for row in heldout if row[3] == ('Image', 'Photo')[row[4]]]
    audit('Public confounded split', public, 128)
    audit('Asset-disjoint counterbalanced split', heldout, 128)
    audit('Asset-disjoint reversed-style slice', reversed_style, 0)
    print('Public prediction vectors are identical, so exact scoring cannot distinguish the two rules on that split.')


if __name__ == '__main__':
    main()
