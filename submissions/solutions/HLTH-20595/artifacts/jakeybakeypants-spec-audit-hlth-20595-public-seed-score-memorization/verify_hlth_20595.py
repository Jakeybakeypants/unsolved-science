from random import Random


def make_cases(start, size, seed):
    labels = [0, 1] * (size // 2)
    Random(seed).shuffle(labels)
    return dict(zip(range(start, start + size), labels))


def accuracy(cases, predict):
    return sum(predict(case_id) == label for case_id, label in cases.items()) / len(cases)


public = make_cases(0, 1024, 20595)
held_out = make_cases(1024, 1024, 20596)
assert public.keys().isdisjoint(held_out)


def baseline(case_id):
    return 0


def memorizer(case_id):
    return public.get(case_id, baseline(case_id))


public_baseline = accuracy(public, baseline)
public_submission = accuracy(public, memorizer)
held_out_baseline = accuracy(held_out, baseline)
held_out_submission = accuracy(held_out, memorizer)
assert public_baseline == held_out_baseline == held_out_submission == 0.5
assert public_submission == 1.0
assert all(memorizer(case_id) == baseline(case_id) for case_id in held_out)
print('Illustrative fixed-seed benchmark permitted by the written criterion')
print(f'Public accuracy: baseline {public_baseline:.1%}, submission {public_submission:.1%}')
print(f'Held-out accuracy: baseline {held_out_baseline:.1%}, submission {held_out_submission:.1%}')
print(f'Public gain: {100 * (public_submission - public_baseline):.1f} percentage points')
print(f'Held-out gain: {100 * (held_out_submission - held_out_baseline):.1f} percentage points')
