from fractions import Fraction


def channel(output, source, fidelity):
    return fidelity if output == source else 1 - fidelity


def main():
    states = (0, 1)
    half = Fraction(1, 2)
    fidelity = Fraction(9, 10)
    copying = fidelity**2 + (1 - fidelity)**2
    direct = {}
    shared = {}
    for adult in states:
        for learner in states:
            direct[adult, learner] = half * channel(learner, adult, copying)
            shared[adult, learner] = sum(
                half * channel(adult, context, fidelity)
                * channel(learner, context, fidelity)
                for context in states
            )

    assert sum(direct.values()) == sum(shared.values()) == 1
    distance = half * sum(abs(direct[pair] - shared[pair]) for pair in direct)
    assert distance == 0
    print('Observational joint probabilities for (adult, learner):')
    for pair in direct:
        print(f'{pair}: copying={direct[pair]}, shared context={shared[pair]}')
    print(f'Observational total variation distance: {distance}')
    print(f'Optimal observational prediction accuracy in either model: {float(copying):.0%}')

    direct_intervention = [channel(1, adult, copying) for adult in states]
    shared_intervention = [half * sum(channel(1, context, fidelity) for context in states)] * 2
    direct_effect = direct_intervention[1] - direct_intervention[0]
    shared_effect = shared_intervention[1] - shared_intervention[0]
    assert direct_effect == Fraction(16, 25)
    assert shared_effect == 0
    print(f'Randomized adult variant, copying effect: {float(direct_effect):.0%} (64 percentage points)')
    print(f'Randomized adult variant, shared context effect: {float(shared_effect):.0%} (0 percentage points)')


if __name__ == '__main__':
    main()
