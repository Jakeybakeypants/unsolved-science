from cmath import exp
from math import cos, pi, sqrt

OMEGA = 2 * pi
TARGET_FUNDAMENTAL = 0.8


def measure(carrier_cycles, modulation):
    primitive = 0.0
    first_moment = 0.0
    second_moment = 0.0
    fundamental = 0j
    for cycle in range(carrier_cycles):
        start = cycle / carrier_cycles
        end = (cycle + 1) / carrier_cycles
        phase = OMEGA * (cycle + 0.5) / carrier_cycles
        duty = (1 + modulation * cos(phase)) / 2
        edge = start + duty * (end - start)
        for left, right, voltage in ((start, edge, 1), (edge, end, -1)):
            duration = right - left
            next_primitive = primitive + voltage * duration
            first_moment += duration * (primitive + next_primitive) / 2
            second_moment += duration * (
                primitive**2 + primitive * next_primitive + next_primitive**2
            ) / 3
            fundamental += voltage * (
                exp(-1j * OMEGA * right) - exp(-1j * OMEGA * left)
            ) / (-1j * OMEGA)
            primitive = next_primitive

    assert abs(primitive) < 1e-12
    peak = 2 * abs(fundamental)
    primitive_variance = second_moment - first_moment**2
    fundamental_variance = (peak / OMEGA)**2 / 2
    # Parseval on the periodic voltage primitive includes every harmonic.
    wthd = sqrt((primitive_variance - fundamental_variance) / fundamental_variance)
    return peak, wthd, 2 * carrier_cycles


def matched_fundamental(carrier_cycles):
    low, high = 0.7, 0.9
    assert measure(carrier_cycles, low)[0] < TARGET_FUNDAMENTAL
    assert measure(carrier_cycles, high)[0] > TARGET_FUNDAMENTAL
    for _ in range(40):
        middle = (low + high) / 2
        if measure(carrier_cycles, middle)[0] < TARGET_FUNDAMENTAL:
            low = middle
        else:
            high = middle
    return measure(carrier_cycles, (low + high) / 2)


def main():
    baseline = matched_fundamental(60)
    higher_rate = matched_fundamental(600)
    for label, result in (("Reference PWM", baseline), ("Higher-rate PWM", higher_rate)):
        peak, wthd, transitions = result
        assert abs(peak - TARGET_FUNDAMENTAL) < 1e-10
        print(f"{label}: fundamental peak={peak:.10f}, WTHD={wthd:.6%}, transitions per period={transitions}")
    gain = baseline[1] / higher_rate[1]
    cost = higher_rate[2] / baseline[2]
    assert gain > 5
    assert cost == 10
    print(f"WTHD improves by {gain:.3f}x while transitions increase by {cost:.0f}x. Both runs use the same PWM law with zero injection.")


if __name__ == "__main__":
    main()
