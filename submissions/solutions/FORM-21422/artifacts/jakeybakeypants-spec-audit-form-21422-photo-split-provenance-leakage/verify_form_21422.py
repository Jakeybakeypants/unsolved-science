from fractions import Fraction
from random import Random


def rows(photos, wording):
    for photo, source_event in photos:
        for claimed_event in ('A', 'B'):
            caption = wording.format(event=claimed_event, photo=photo)
            yield photo, caption, int(claimed_event != source_event)


def event(caption):
    return caption.split('Event ')[1].split()[0]


def fit(records):
    return {photo: event(caption) for photo, caption, label in records if label == 0}


def score(name, records, known):
    total = [0, 0]
    correct = [0, 0]
    seen = set()
    for photo, caption, label in records:
        prediction = int(event(caption) != known.get(photo, 'A'))
        total[label] += 1
        correct[label] += int(prediction == label)
        if photo in known:
            seen.add(photo)
    accuracy = Fraction(sum(correct), sum(total))
    balanced_accuracy = sum(Fraction(c, n) for c, n in zip(correct, total)) / 2
    print(f'{name}: training photos in test={len(seen)}; correct={sum(correct)}/{sum(total)}; accuracy={accuracy}; balanced accuracy={balanced_accuracy}; correct by class={correct}; count by class={total}')
    return accuracy, balanced_accuracy, len(seen)


def main():
    rng = Random(21422)
    photo_ids = [f'{token:08x}' for token in rng.sample(range(2**32), 64)]
    photos = list(zip(photo_ids, ['A', 'B'] * 32))
    training_photos, novel_photos = photos[:32], photos[32:]
    train = list(rows(training_photos, 'Event {event} as shown in archive photo {photo}'))
    same_photo = list(rows(training_photos, 'Event {event} pictured in this press photo {photo}'))
    new_photo = list(rows(novel_photos, 'Event {event} pictured in this press photo {photo}'))
    assert len(train) == len(same_photo) == len(new_photo) == 64
    train_examples = {(photo, caption) for photo, caption, _ in train}
    assert not train_examples.intersection((photo, caption) for photo, caption, _ in same_photo + new_photo)
    known = fit(train)
    assert score('Caption-disjoint test', same_photo, known) == (1, 1, 32)
    assert score('Photo-disjoint test', new_photo, known) == (Fraction(1, 2), Fraction(1, 2), 0)
    print('Same lookup detector and exact scoring rule: 50 percentage points of apparent performance from photo overlap.')
    print('Synthetic specification witness, not a run of the pending catalog adapter or the source challenge evaluator.')


if __name__ == '__main__':
    main()
