from fractions import Fraction
from itertools import combinations


def integrity_rate(corpus, judgments):
    return Fraction(sum(judgments[item] for item in corpus), len(corpus))


def main():
    # Synthetic passages with fixed judgments and a fixed scoring rule.
    judgments = {'A': 1, 'B': 1, 'C': 0, 'D': 0}
    threshold = Fraction(3, 4)
    corpora = tuple(combinations(judgments, 2))
    rates = {corpus: integrity_rate(corpus, judgments) for corpus in corpora}
    repeated = {corpus: integrity_rate(corpus, dict(reversed(tuple(judgments.items())))) for corpus in corpora}
    assert rates == repeated
    accepted = sum(rate >= threshold for rate in rates.values())
    full_rate = integrity_rate(tuple(judgments), judgments)
    assert len(corpora) == 6 and accepted == 1
    assert rates[('A', 'B')] == 1 and rates[('C', 'D')] == 0
    assert full_rate == Fraction(1, 2) < threshold
    print(f'Identical results on repeat for {len(corpora)}/{len(corpora)} equal-size corpora')
    print(f'At the same {threshold:.0%} threshold: {accepted} pass, {len(corpora) - accepted} fail')
    print(f"Positive-only subset: {rates[('A', 'B')]:.0%}; negative-only subset: {rates[('C', 'D')]:.0%}; full corpus: {full_rate:.0%}")


if __name__ == '__main__':
    main()
