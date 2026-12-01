from random import Random


def make_atlas(seed, first_id):
    rng = Random(seed)
    labels = [0] * 100 + [1] * 100
    rng.shuffle(labels)
    marker = labels.copy()
    for diagnosis in (0, 1):
        positions = [i for i, label in enumerate(labels) if label == diagnosis]
        for i in rng.sample(positions, 20):
            marker[i] = 1 - marker[i]
    return [(first_id + i, marker[i], label) for i, label in enumerate(labels)]


def baseline(record_id, marker):
    return marker


def count_correct(rows, predict):
    return sum(predict(record_id, marker) == label for record_id, marker, label in rows)


fixed = make_atlas(20165, 0)
fresh = make_atlas(90731, 1000)
answers = {record_id: label for record_id, marker, label in fixed}
assert set(answers).isdisjoint(record_id for record_id, marker, label in fresh)


def lookup(record_id, marker):
    return answers.get(record_id, 0)


for name, rows, expected in [('fixed fixture', fixed, (160, 200)), ('unseen fixture', fresh, (160, 100))]:
    b = count_correct(rows, baseline)
    m = count_correct(rows, lookup)
    assert (b, m) == expected
    delta = 100 * (m - b) / len(rows)
    print(f'{name}: baseline {b}/{len(rows)}, lookup {m}/{len(rows)}, margin {delta:+.1f} percentage points')

assert all(lookup(record_id, 0) == lookup(record_id, 1) for record_id, marker, label in fixed + fresh)
print('The lookup beats the fixed-fixture baseline while ignoring the diagnostic feature and losing on unseen records.')
