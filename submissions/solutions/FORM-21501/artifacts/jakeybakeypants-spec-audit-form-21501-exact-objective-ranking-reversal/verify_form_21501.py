from fractions import Fraction


def score(outcome, energy_weight):
    alignment_success, energy_cost = outcome
    return alignment_success - energy_weight * energy_cost


def main():
    # Synthetic witness with a common task and fixed energy units.
    candidates = {
        'heterogeneous': (Fraction(99, 100), Fraction(4)),
        'universal': (Fraction(90, 100), Fraction(1)),
    }
    winners = []
    for weight in (Fraction(1, 100), Fraction(1, 25)):
        scores = {name: score(outcome, weight) for name, outcome in candidates.items()}
        margin = scores['heterogeneous'] - scores['universal']
        winners.append(max(scores, key=scores.get))
        print(f'Energy weight {weight}: heterogeneous={scores["heterogeneous"]}, universal={scores["universal"]}, heterogeneous minus universal={margin}, winner={winners[-1]}')
    alignment_gain = candidates['heterogeneous'][0] - candidates['universal'][0]
    energy_increase = candidates['heterogeneous'][1] - candidates['universal'][1]
    crossover = alignment_gain / energy_increase
    assert alignment_gain == Fraction(9, 100)
    assert energy_increase == 3
    assert crossover == Fraction(3, 100)
    assert winners == ['heterogeneous', 'universal']
    print(f'Fixed alignment gain={alignment_gain}, fixed energy increase={energy_increase}, exact tie weight={crossover}')
    print('The same outcome table supports opposite winners under two positive energy weights.')


if __name__ == '__main__':
    main()
