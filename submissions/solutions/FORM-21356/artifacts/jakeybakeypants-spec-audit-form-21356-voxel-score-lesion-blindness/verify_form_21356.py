from fractions import Fraction
from itertools import product


def box(x, y, z, a, b, c):
    return set(product(range(x, x + a), range(y, y + b), range(z, z + c)))


def components(mask):
    pending = set(mask)
    result = []
    while pending:
        seed = pending.pop()
        component = {seed}
        stack = [seed]
        while stack:
            x, y, z = stack.pop()
            for p in ((x-1,y,z), (x+1,y,z), (x,y-1,z), (x,y+1,z), (x,y,z-1), (x,y,z+1)):
                if p in pending:
                    pending.remove(p)
                    component.add(p)
                    stack.append(p)
        result.append(component)
    return result


def scores(ref, pred, shape):
    assert all(0 <= x < shape[0] and 0 <= y < shape[1] and 0 <= z < shape[2] for x, y, z in ref | pred)
    tp = len(ref & pred)
    fp = len(pred - ref)
    fn = len(ref - pred)
    tn = shape[0] * shape[1] * shape[2] - tp - fp - fn
    dice = Fraction(2 * tp, 2 * tp + fp + fn)
    r = components(ref)
    p = components(pred)
    matches = [(i, j) for i, u in enumerate(r) for j, v in enumerate(p)
               if 2 * len(u & v) >= len(u | v)]
    assert len({i for i, j in matches}) == len(matches)
    assert len({j for i, j in matches}) == len(matches)
    return (tp, fp, fn, tn), dice, len(p), Fraction(len(matches), len(r)), Fraction(len(matches), len(p))


def main():
    big = box(0, 0, 0, 20, 20, 20)
    small = set().union(*(box(25 + 3*i, 4, 4, 2, 2, 2) for i in range(10)))
    decoys = set().union(*(box(25 + 3*i, 28, 4, 2, 2, 2) for i in range(10)))
    ref = big | small
    accurate = (ref - box(19, 0, 0, 1, 4, 20)) | box(20, 4, 0, 1, 4, 20)
    assert sorted(map(len, components(ref))) == [8] * 10 + [8000]
    a, b, c = [scores(ref, pred, (64, 64, 32)) for pred in (accurate, big | decoys, big)]
    assert a[:3] == b[:3] == ((8000, 80, 80, 122912), Fraction(100, 101), 11)
    assert a[3:] == (Fraction(1), Fraction(1))
    assert b[3:] == (Fraction(1, 11), Fraction(1, 11))
    assert c[1] == Fraction(200, 201) > a[1] and c[3] == Fraction(1, 11)
    for label, row in zip(('all lesions located', 'small lesions replaced by decoys', 'large lesion only'), (a, b, c)):
        counts, dice, n, recall, precision = row
        print(f'{label}: TP,FP,FN,TN={counts}; Dice={dice}; predicted lesions={n}; lesion recall={recall}; lesion precision={precision}')
    print(f'Equal-Dice lesion recall gap: {a[3] - b[3]}')
    print(f'Dice gain from predicting only the large lesion: {c[1] - a[1]}')


if __name__ == '__main__':
    main()
