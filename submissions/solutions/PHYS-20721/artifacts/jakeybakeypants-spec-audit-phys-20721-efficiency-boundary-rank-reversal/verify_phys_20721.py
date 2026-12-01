from fractions import Fraction


def efficiencies(battery_input, shaft_output, useful_output):
    assert 0 < useful_output <= shaft_output <= battery_input
    battery_to_shaft_loss = battery_input - shaft_output
    shaft_to_useful_loss = shaft_output - useful_output
    assert battery_input == useful_output + battery_to_shaft_loss + shaft_to_useful_loss
    return Fraction(useful_output, shaft_output), Fraction(useful_output, battery_input)


def main():
    # Synthetic civil electric-aircraft power accounts in common arbitrary units.
    # Both cases use the same battery input and conserve energy.
    a_shaft, a_battery = efficiencies(100, 60, 48)
    b_shaft, b_battery = efficiencies(100, 90, 63)
    assert a_shaft > b_shaft
    assert a_battery < b_battery
    print(f'Shaft-to-useful efficiency: A={a_shaft}, B={b_shaft}; A wins by {a_shaft - b_shaft}')
    print(f'Battery-to-useful efficiency: A={a_battery}, B={b_battery}; B wins by {b_battery - a_battery}')
    cutoff = Fraction(3, 4)
    assert a_shaft >= cutoff > a_battery
    print(f'At an illustrative cutoff of {cutoff}, the same A passes on the shaft boundary and fails on the battery boundary.')
    print('All comparisons are exact. This is a specification counterexample, not a run of the pending verifier.')


if __name__ == '__main__':
    main()
