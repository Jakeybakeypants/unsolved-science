from fractions import Fraction
from math import exp, expm1


def equilibrium_occupancy(concentration, association, dissociation):
    return concentration / (concentration + dissociation / association)


def occupancy_after_step(concentration, time, association, dissociation):
    rate = association * concentration + dissociation
    equilibrium = float(equilibrium_occupancy(concentration, association, dissociation))
    return -equilibrium * expm1(-float(rate) * time)


def occupancy_after_washout(initial_occupancy, time, dissociation):
    return initial_occupancy * exp(-float(dissociation) * time)


def main():
    # Synthetic one-site binding models in normalized units.
    fast = (Fraction(1), Fraction(1))
    slow = (Fraction(1, 100), Fraction(1, 100))
    concentrations = [Fraction(10) ** power for power in range(-4, 5)]
    assert fast[1] / fast[0] == slow[1] / slow[0] == 1
    errors = [abs(equilibrium_occupancy(c, *fast) - equilibrium_occupancy(c, *slow)) for c in concentrations]
    assert max(errors) == 0

    challenge_concentration = Fraction(1)
    challenge_time = 1.0
    fast_step = occupancy_after_step(challenge_concentration, challenge_time, *fast)
    slow_step = occupancy_after_step(challenge_concentration, challenge_time, *slow)
    initial_occupancy = float(equilibrium_occupancy(challenge_concentration, *fast))
    fast_washout = occupancy_after_washout(initial_occupancy, challenge_time, fast[1])
    slow_washout = occupancy_after_washout(initial_occupancy, challenge_time, slow[1])
    assert fast_step / slow_step > 40
    assert slow_washout - fast_washout > 0.30

    print(f'Maximum exact equilibrium occupancy difference across {len(concentrations)} doses: {max(errors)}')
    print(f'Association and dissociation rates each differ by a factor of {fast[0] / slow[0]}.')
    print(f'Occupancy one time unit after ligand addition: fast={fast_step:.6f}, slow={slow_step:.6f}, ratio={fast_step / slow_step:.2f}')
    print(f'Occupancy one time unit after washout from equilibrium: fast={fast_washout:.6f}, slow={slow_washout:.6f}, gap={100 * (slow_washout - fast_washout):.2f} percentage points')


if __name__ == '__main__':
    main()
