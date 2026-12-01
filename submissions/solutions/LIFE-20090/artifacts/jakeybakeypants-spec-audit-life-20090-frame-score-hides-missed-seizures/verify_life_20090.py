def mark(mask, start, length):
    mask[start:start + length] = [True] * length


def measure(truth, pred, events):
    tp = sum(t and p for t, p in zip(truth, pred))
    fp = sum(not t and p for t, p in zip(truth, pred))
    fn = sum(t and not p for t, p in zip(truth, pred))
    tn = len(truth) - tp - fp - fn
    hits = sum(any(pred[start:end]) for start, end in events)
    return (tp, fp, fn, tn), 2 * tp / (2 * tp + fp + fn), hits / len(events)


def main():
    n = 600
    starts = (100, 200, 300, 400)
    events = [(s, s + 20) for s in starts]
    truth = [False] * n
    for s in starts:
        mark(truth, s, 20)

    baseline = [False] * n
    concentrated = [False] * n
    distributed = [False] * n
    for s in starts:
        mark(baseline, s, 9)
        mark(distributed, s, 10)
    for s in starts[:2]:
        mark(concentrated, s, 20)
    for s in (10, 30, 50, 70):
        for pred in (baseline, concentrated, distributed):
            mark(pred, s, 1)
    for s in (500, 520, 540, 560):
        mark(baseline, s, 1)

    b = measure(truth, baseline, events)
    c = measure(truth, concentrated, events)
    d = measure(truth, distributed, events)
    print('Identical fixed labels and scoring: 600 one-second frames, 4 reference seizures')
    for name, (counts, f1, recall) in zip(('illustrative baseline', 'concentrated detector', 'distributed detector'), (b, c, d)):
        print(f'{name}: TP/FP/FN/TN={counts}, frame F1={f1:.6f}, event recall={recall:.0%}')
    assert c[1] > b[1] and c[2] < b[2]
    assert c[:2] == d[:2] and c[2] == 0.5 and d[2] == 1.0
    print(f'Frame F1 improves by {c[1] - b[1]:.6f} while event recall falls by {100 * (b[2] - c[2]):.0f} percentage points')
    print('Identical frame confusion matrices can also hide a twofold difference in seizure-event recall.')


if __name__ == '__main__':
    main()
