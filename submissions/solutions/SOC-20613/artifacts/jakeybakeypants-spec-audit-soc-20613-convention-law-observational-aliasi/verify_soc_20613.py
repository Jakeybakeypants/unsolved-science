from random import Random


def design(seed, first_id):
    rng = Random(seed)
    rows = []
    for convention in (0, 1):
        shocks = [0] * 28 + [1] * 4
        rng.shuffle(shocks)
        for shock in shocks:
            rows.append((first_id + len(rows), convention, convention, shock))
    return rows


def outcomes(rows, mechanism, set_law=None):
    return [((law if set_law is None else set_law) if mechanism == 'law' else convention) ^ shock
            for _, convention, law, shock in rows]


def brier(probabilities, labels):
    return sum((p - y) ** 2 for p, y in zip(probabilities, labels)) / len(labels)


def main():
    public = design(20613, 0)
    fresh = design(20614, 64)
    public_labels = outcomes(public, 'law')
    table = {row[0]: label for row, label in zip(public, public_labels)}
    for name, rows in (('public', public), ('fresh', fresh)):
        labels = outcomes(rows, 'law')
        disagreements = sum(a != b for a, b in zip(labels, outcomes(rows, 'convention')))
        baseline = brier([0.125 + 0.75 * row[1] for row in rows], labels)
        lookup = brier([table.get(row[0], 0.5) for row in rows], labels)
        print(f'{name}: mechanism disagreements={disagreements}/{len(rows)}, baseline Brier={baseline:.6f}, lookup Brier={lookup:.6f}')
        assert disagreements == 0
        assert baseline == 0.109375
        assert lookup == (0.0 if name == 'public' else 0.25)
    stratum = [row for row in fresh if row[1] == 0]
    effects = []
    for mechanism in ('law', 'convention'):
        p0 = sum(outcomes(stratum, mechanism, set_law=0)) / len(stratum)
        p1 = sum(outcomes(stratum, mechanism, set_law=1)) / len(stratum)
        effects.append(p1 - p0)
        print(f'{mechanism}-driven world at convention=0: P(Y=1 | do(law=0))={p0:.3f}, P(Y=1 | do(law=1))={p1:.3f}, effect={p1 - p0:+.3f}')
    assert effects == [0.75, 0.0]


if __name__ == '__main__':
    main()
