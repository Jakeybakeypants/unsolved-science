def screen(train, test):
    source_labels = {source: label for source, _, label in train}
    correct = sum(source_labels.get(source, 0) == label for source, _, label in test)
    return correct, len(test)


def main():
    # Synthetic corpus with balanced labels and ten passage records per source.
    corpus = [(source, passage, source % 2) for source in range(100) for passage in range(10)]
    passage_train = [row for row in corpus if row[1] < 8]
    passage_test = [row for row in corpus if row[1] >= 8]
    source_train = [row for row in corpus if row[0] < 80]
    source_test = [row for row in corpus if row[0] >= 80]
    for name, train, test in [('Held-out passages', passage_train, passage_test), ('Held-out sources', source_train, source_test)]:
        overlap = len({row[0] for row in train} & {row[0] for row in test})
        correct, total = screen(train, test)
        print(f'{name}: {correct}/{total} correct ({correct / total:.1%}), {overlap} shared source IDs')
    assert screen(passage_train, passage_test) == (200, 200)
    assert screen(source_train, source_test) == (100, 200)
    assert {row[0] for row in source_train}.isdisjoint(row[0] for row in source_test)
    print('Accuracy falls by 50 percentage points when the test sources are unseen.')


if __name__ == '__main__':
    main()
