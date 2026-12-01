from fractions import Fraction


def percent(rate):
    return f"{100 * float(rate):.1f}%"


def points(rate):
    return f"{100 * float(rate):+.1f} percentage points"


def main():
    # Synthetic comparison with a common eligibility rule and fixed follow-up.
    eligible = 100
    admitted = 20
    admitted_crossings = 18
    comparison_crossings = 60
    excluded = eligible - admitted

    admitted_rate = Fraction(admitted_crossings, admitted)
    comparison_rate = Fraction(comparison_crossings, eligible)
    lower = Fraction(admitted_crossings, eligible)
    upper = Fraction(admitted_crossings + excluded, eligible)

    reported_difference = admitted_rate - comparison_rate
    lower_difference = lower - comparison_rate
    upper_difference = upper - comparison_rate

    assert reported_difference == Fraction(30, 100)
    assert lower_difference == Fraction(-42, 100)
    assert upper_difference == Fraction(38, 100)
    assert lower_difference < 0 < upper_difference

    print(f"Builder crossing rate among admitted ventures: {percent(admitted_rate)}")
    print(f"Comparison crossing rate among all eligible ventures: {percent(comparison_rate)}")
    print(f"Apparent advantage from mixed denominators: {points(reported_difference)}")
    print(f"If no excluded ventures cross: {percent(lower)} overall, {points(lower_difference)} versus comparison")
    print(f"If all excluded ventures cross: {percent(upper)} overall, {points(upper_difference)} versus comparison")
    print("Both scenarios yield identical admitted-venture and comparison records.")


if __name__ == "__main__":
    main()
