from random import Random


def make_cases(seed):
    rng = Random(seed)
    labels = [0, 1] * 50
    rng.shuffle(labels)
    flipped = set(rng.sample(range(len(labels)), 10))
    cases = []
    for index, label in enumerate(labels):
        image = [rng.randrange(256) for _ in range(64)]
        signal = label ^ int(index in flipped)
        image[27], image[28] = (192, 64) if signal else (64, 192)
        cases.append((tuple(image), label))
    return cases


def baseline(image):
    return int(image[27] > image[28])


def score(predict, cases):
    return sum(predict(image) == label for image, label in cases)


def main():
    public_cases = make_cases(20057)
    fresh_cases = make_cases(20058)
    public_answers = dict(public_cases)

    def memorizer(image):
        return public_answers.get(image, 0)

    overlap = len(public_answers.keys() & dict(fresh_cases).keys())
    public_scores = score(baseline, public_cases), score(memorizer, public_cases)
    fresh_scores = score(baseline, fresh_cases), score(memorizer, fresh_cases)
    assert public_cases == make_cases(20057)
    assert len(public_answers) == len(dict(fresh_cases)) == 100
    assert overlap == 0
    assert public_scores == (90, 100)
    assert fresh_scores == (90, 50)
    print(f'Public seed: baseline {public_scores[0]}/100, memorizer {public_scores[1]}/100')
    print(f'Fresh seed: baseline {fresh_scores[0]}/100, memorizer {fresh_scores[1]}/100')
    print(f'Exact image overlap: {overlap}')
    print('The same predictor gains 10 percentage points on the public seed and loses 40 on the fresh seed.')


if __name__ == '__main__':
    main()
