from fractions import Fraction
from math import exp, sqrt


def payoff(row, column, matrix):
    return sum(row[i] * matrix[i][j] * column[j] for i in range(2) for j in range(2))


def replicator_rhs(strategy, matrix):
    return strategy[0] * (payoff((1, 0), strategy, matrix) - payoff(strategy, strategy, matrix))


def perturbed_frequency(sign, initial_frequency, time):
    # For y = 2x - 1 the replicator equation is dy/dt = sign * y * (1 - y*y).
    initial_y = 2 * initial_frequency - 1
    y = initial_y / sqrt(initial_y**2 + (1 - initial_y**2) * exp(-2 * sign * time))
    return (1 + y) / 2


def main():
    resident = (Fraction(1, 2), Fraction(1, 2))
    mutant = (Fraction(1), Fraction(0))
    epsilon = Fraction(1, 100)
    mixture = tuple((1 - epsilon) * p + epsilon * q for p, q in zip(resident, mutant))
    end_frequencies = {}
    for sign in (-1, 1):
        matrix = ((sign, -sign), (-sign, sign))
        rhs = replicator_rhs(resident, matrix)
        resident_payoff = payoff(resident, resident, matrix)
        rare_mutant_payoff = payoff(mutant, resident, matrix)
        invasion_advantage = payoff(mutant, mixture, matrix) - payoff(resident, mixture, matrix)
        assert rhs == resident_payoff == rare_mutant_payoff == 0
        # At any positive mutant fraction, the resident's advantage over a distinct mutant q is
        # -sign * epsilon * (2*q[0] - 1)**2, so only sign = -1 is an ESS.
        assert invasion_advantage == sign * epsilon
        end_frequencies[sign] = perturbed_frequency(sign, float(mixture[0]), 5)
        print(f'sign={sign:+d}, resident velocity={rhs}, resident payoff={resident_payoff}, mutant payoff against resident={rare_mutant_payoff}, mutant advantage at 1%={invasion_advantage}, perturbed x(5)={end_frequencies[sign]:.6f}')
    assert end_frequencies[-1] < float(mixture[0]) < end_frequencies[1]
    print('Both unperturbed trajectories are identically 0.5. Only the negative-sign resident resists invasion.')


if __name__ == '__main__':
    main()
