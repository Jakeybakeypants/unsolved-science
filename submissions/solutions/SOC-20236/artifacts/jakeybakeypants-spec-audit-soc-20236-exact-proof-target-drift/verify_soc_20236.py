from fractions import Fraction


def marginal(law, coordinate):
    return {demand: sum(weight for scenario, weight in law if scenario[coordinate] == demand) for demand in (0, 2)}


def cost(law, stock):
    return stock + sum(weight * 3 * max(0, sum(scenario) - stock) for scenario, weight in law)


def main():
    half = Fraction(1, 2)
    laws = {
        'synchronized': [((0, 0), half), ((2, 2), half)],
        'offset': [((0, 2), half), ((2, 0), half)],
    }
    synchronized, offset = laws.values()
    for coordinate in (0, 1):
        assert marginal(synchronized, coordinate) == marginal(offset, coordinate) == {0: half, 2: half}
    print('Both outlets under both laws: P(demand=0)=1/2 and P(demand=2)=1/2')
    print('P(total demand exceeds 2): synchronized=1/2, offset=0')
    costs = {name: [cost(law, stock) for stock in range(5)] for name, law in laws.items()}
    assert costs['synchronized'] == [6, Fraction(11, 2), 5, Fraction(9, 2), 4]
    assert costs['offset'] == [6, 4, 2, 3, 4]
    for name, values in costs.items():
        optima = [stock for stock, value in enumerate(values) if value == min(values)]
        assert len(optima) == 1
        print(f'{name}: costs for stock 0 through 4 = ' + ', '.join(map(str, values)))
        print(f'{name}: unique optimum stock={optima[0]}, cost={min(values)}')
    synchronized_regret = costs['synchronized'][2] - costs['synchronized'][4]
    offset_regret = costs['offset'][4] - costs['offset'][2]
    assert (synchronized_regret, offset_regret) == (1, 2)
    print(f'Swapping the exact optima yields regrets of {synchronized_regret} and {offset_regret}, respectively')


if __name__ == '__main__':
    main()
