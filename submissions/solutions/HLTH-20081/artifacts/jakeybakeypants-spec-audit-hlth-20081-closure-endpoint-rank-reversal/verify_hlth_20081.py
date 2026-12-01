from fractions import Fraction as F

INITIAL_AREA = 100
DAYS = range(5)


def trajectory(final_contraction, final_epithelium):
    rows = []
    for day in DAYS:
        contraction = F(day * final_contraction, 4)
        epithelium = F(day * final_epithelium, 4)
        bed = INITIAL_AREA - contraction
        open_area = bed - epithelium
        assert 0 <= epithelium <= bed <= INITIAL_AREA
        rows.append((open_area, epithelium, bed))
    assert rows[0] == (INITIAL_AREA, 0, INITIAL_AREA)
    assert all(a[0] >= b[0] and a[1] <= b[1] and a[2] >= b[2]
               for a, b in zip(rows, rows[1:]))
    return rows


def metrics(rows):
    closure = [1 - row[0] / INITIAL_AREA for row in rows]
    mean_closure = sum((a + b) / 2 for a, b in zip(closure, closure[1:])) / (len(rows) - 1)
    _, epithelium, bed = rows[-1]
    return closure[-1], mean_closure, epithelium / INITIAL_AREA, epithelium / bed


def main():
    baseline = trajectory(10, 50)
    contraction_led = trajectory(75, 5)
    epithelium_led = trajectory(5, 75)
    b, c, e = map(metrics, (baseline, contraction_led, epithelium_led))
    assert [row[0] for row in contraction_led] == [row[0] for row in epithelium_led]
    assert c[:2] == e[:2] == (F(4, 5), F(2, 5))
    assert b[:2] == (F(3, 5), F(3, 10))
    assert c[0] > b[0] and c[1] > b[1]
    assert c[2] < b[2] < e[2] and c[3] < b[3] < e[3]
    print('Synthetic specification witness; not a test of a deployed verifier.')
    print('Case: final closure | time-average closure | epithelial area / initial area | epithelial area / remaining bed')
    for label, result in [('Baseline', b), ('Contraction-led', c), ('Epithelium-led', e)]:
        print(label + ': ' + ' | '.join(f'{float(x):.2%}' for x in result))
    print('Both candidates have the same open-area trajectory:', [int(row[0]) for row in contraction_led])
    print('Contraction-led vs baseline: +20 percentage points of final closure, but -45 percentage points of epithelial area relative to initial area.')


if __name__ == '__main__':
    main()
