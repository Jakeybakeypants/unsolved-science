import math

H, W = 100, 200

CRITERIA = ('Two-stage validation: reproducible in-silico / analytical screening '
            'followed by experimental lab confirmation or expert review.')
TITLE = 'STS MICCAI 2023 Challenge: Grand challenge on 2D and 3D semi-supervised tooth segmentation'


def blank():
    return [[0] * W for _ in range(H)]


def teeth():
    m = blank()
    for i in range(16):
        x0 = 4 + 12 * i
        for y in range(40, 60):
            for x in range(x0, x0 + 8):
                m[y][x] = 1
    return m


def box():
    m = blank()
    for y in range(40, 60):
        for x in range(4, 192):
            m[y][x] = 1
    return m


def counts(g, p):
    tp = fp = fn = tn = 0
    for rg, rp in zip(g, p):
        for a, b in zip(rg, rp):
            if a and b:
                tp += 1
            elif b:
                fp += 1
            elif a:
                fn += 1
            else:
                tn += 1
    return tp, fp, fn, tn


def dice(c, empty_value):
    tp, fp, fn, tn = c
    d = 2 * tp + fp + fn
    return empty_value if d == 0 else 2 * tp / d


def acc(c):
    return (c[0] + c[3]) / sum(c)


def n_runs(m, y=50):
    r = 0
    prev = 0
    for v in m[y]:
        if v and not prev:
            r += 1
        prev = v
    return r


def main():
    gt = teeth()
    fg = sum(sum(r) for r in gt) / (H * W)
    print('synthetic panoramic mask, foreground fraction = %.4f' % fg)

    # 1. Spec names no metric/dataset/threshold: keyword audit of criteria text
    low = CRITERIA.lower()
    kws = ['dice', 'iou', 'hausdorff', 'threshold', 'dataset', 'split',
           'held-out', 'test set', 'label', 'segmentation', 'tooth']
    found = [k for k in kws if k in low]
    print('segmentation-relevant keywords found in criteria:', found)
    print('wet-lab token present in criteria:', 'lab' in low,
          '| task is a computational image-segmentation challenge:', 'segmentation' in TITLE.lower())
    assert found == []

    # 2. Degenerate all-background predictor under un-pinned metric choice
    bg = blank()
    c_bg = counts(gt, bg)
    print('ALL-BACKGROUND: pixel accuracy = %.4f, foreground Dice = %.4f' % (acc(c_bg), dice(c_bg, 1.0)))
    assert acc(c_bg) > 0.87 and dice(c_bg, 1.0) == 0.0

    # 3. Merged bounding-box predictor: high semantic Dice, zero tooth separation
    bx = box()
    c_bx = counts(gt, bx)
    print('ARCH BOX: Dice = %.4f, pixel accuracy = %.4f, tooth runs pred/gt = %d/%d'
          % (dice(c_bx, 1.0), acc(c_bx), n_runs(bx), n_runs(gt)))
    assert dice(c_bx, 1.0) > 0.8 and n_runs(bx) == 1 and n_runs(gt) == 16

    # 4. Empty-mask convention flips macro Dice of the all-background predictor
    gts = [teeth() for _ in range(6)] + [blank() for _ in range(4)]
    cs = [counts(g, bg) for g in gts]
    m1 = sum(dice(c, 1.0) for c in cs) / len(cs)
    m0 = sum(dice(c, 0.0) for c in cs) / len(cs)
    ma = sum(acc(c) for c in cs) / len(cs)
    print('ALL-BACKGROUND on 10 images (4 empty): macro Dice(empty=1) = %.3f, Dice(empty=0) = %.3f, mean pixel acc = %.4f'
          % (m1, m0, ma))
    assert abs(m1 - 0.4) < 1e-9 and m0 == 0.0 and ma > 0.92

    # 5. Semi-supervised label-leakage: output is indistinguishable from a perfect model
    leak = [row[:] for row in gt]
    c_lk = counts(gt, leak)
    print('LABEL-LEAK copy of hidden test labels: Dice = %.4f (identical to ideal model; no provenance check possible)'
          % dice(c_lk, 1.0))
    assert dice(c_lk, 1.0) == 1.0

    print('RESULT: no metric, threshold, dataset split, or provenance rule is fixed; the same predictions pass or fail '
          'depending on metric/convention, and the verifier tier demands wet-lab confirmation for a purely computational task.')


main()
