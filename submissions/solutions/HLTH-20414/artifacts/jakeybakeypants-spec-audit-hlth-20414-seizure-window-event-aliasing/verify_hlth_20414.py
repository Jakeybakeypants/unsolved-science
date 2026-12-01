from math import isclose

# Each index represents one second in a synthetic labeled recording.
events = [(600 * i + 30, 300 if i < 10 else 10) for i in range(100)]
recording_seconds = 60000
truth = {t for start, length in events for t in range(start, start + length)}
shared_false_alarm = set(range(0, 20))
all_onsets = shared_false_alarm | {
    t for start, length in events
    for t in range(start, start + (210 if length == 300 else length))
}
long_only = shared_false_alarm | {
    t for start, length in events if length == 300
    for t in range(start, start + length)
}

def measure(alarms):
    tp = len(alarms & truth)
    fp = len(alarms - truth)
    fn = len(truth - alarms)
    tn = recording_seconds - tp - fp - fn
    starts = {t for t in alarms if t - 1 not in alarms}
    # The matching windows are disjoint, so alarms cannot receive double credit.
    matched = sum(any(t in starts for t in range(start, start + 5)) for start, _ in events)
    return (tp, fp, fn, tn), matched, len(starts) - matched

left, right = measure(all_onsets), measure(long_only)
assert left == ((3000, 20, 900, 56080), 100, 1)
assert right == ((3000, 20, 900, 56080), 10, 1)
for name, (counts, matched, false_events) in [('all-onsets', left), ('long-only', right)]:
    tp, fp, fn, tn = counts
    f1 = 2 * tp / (2 * tp + fp + fn)
    accuracy = (tp + tn) / recording_seconds
    recall = matched / len(events)
    print(f'{name}: TP/FP/FN/TN={counts}, window F1={f1:.6f}, window accuracy={accuracy:.6f}, onset recall={matched}/{len(events)} ({recall:.1%}), false alarm events={false_events}')
gap = (left[1] - right[1]) / len(events)
assert isclose(gap, 0.9)
print(f'Identical pooled window evidence and false alarm counts conceal a {100 * gap:.0f}-percentage-point onset recall gap.')