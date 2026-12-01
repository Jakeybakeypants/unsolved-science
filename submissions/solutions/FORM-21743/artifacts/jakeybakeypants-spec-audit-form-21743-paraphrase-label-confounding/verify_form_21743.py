from fractions import Fraction
from itertools import product


def score(predict, pairs):
    rows = [(entity, relation, wording) for entity, relation in pairs for wording in (0, 1)]
    return Fraction(sum(predict(*row) == row[1] for row in rows), len(rows))


def consistent(predict, pairs):
    return Fraction(sum(predict(entity, relation, 0) == predict(entity, relation, 1) for entity, relation in pairs), len(pairs))


def main():
    diagonal = [(0, 0), (1, 1)]
    off_diagonal = [(0, 1), (1, 0)]
    crossed = list(product(range(2), repeat=2))
    relation_rule = lambda entity, relation, wording: relation
    entity_rule = lambda entity, relation, wording: entity

    for name, predict in [('relation rule', relation_rule), ('entity shortcut', entity_rule)]:
        observed_accuracy = score(predict, diagonal)
        crossed_consistency = consistent(predict, crossed)
        off_diagonal_accuracy = score(predict, off_diagonal)
        crossed_accuracy = score(predict, crossed)
        print(f'{name}: observed accuracy={observed_accuracy}, crossed paraphrase agreement={crossed_consistency}, off-diagonal accuracy={off_diagonal_accuracy}, crossed accuracy={crossed_accuracy}')
        assert observed_accuracy == crossed_consistency == 1
        assert off_diagonal_accuracy == (1 if name == 'relation rule' else 0)
        assert crossed_accuracy == (1 if name == 'relation rule' else Fraction(1, 2))

    print('Exact observed accuracy and paraphrase agreement leave a 100 percentage point gap on unseen entity-relation combinations.')


if __name__ == '__main__':
    main()
