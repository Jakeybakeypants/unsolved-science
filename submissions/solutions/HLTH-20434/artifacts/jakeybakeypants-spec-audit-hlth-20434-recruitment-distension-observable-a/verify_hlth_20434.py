from fractions import Fraction


def recruitment_model(load):
    newly_aerated = 100 * load**2
    volume = 300 * (3 + load) + 2 * newly_aerated
    return volume, newly_aerated


def distension_model(load):
    volume_per_open_unit = 3 + load + Fraction(2, 3) * load**2
    return 300 * volume_per_open_unit, 0


def main():
    loads = [Fraction(index, 10) for index in range(11)]
    recruitment = [recruitment_model(load) for load in loads]
    distension = [distension_model(load) for load in loads]
    max_volume_error = max(abs(a[0] - b[0]) for a, b in zip(recruitment, distension))
    max_slope_error = max(
        abs((a1[0] - a0[0]) - (b1[0] - b0[0])) / (p1 - p0)
        for a0, a1, b0, b1, p0, p1 in zip(
            recruitment, recruitment[1:], distension, distension[1:], loads, loads[1:]
        )
    )
    volume_gain = recruitment[-1][0] - recruitment[0][0]
    recruited_a = recruitment[-1][1]
    recruited_b = distension[-1][1]
    assert max_volume_error == max_slope_error == 0
    assert volume_gain == 500 and recruited_a == 100 and recruited_b == 0
    print(f'Sampled normalized loads: {len(loads)}')
    print(f'Maximum total-volume difference: {max_volume_error} mL')
    print(f'Maximum finite-difference slope difference: {max_slope_error} mL per normalized load')
    print(f'End-to-end volume increase in both models: {volume_gain} mL')
    print(f'Newly aerated units: {recruited_a} versus {recruited_b} out of 400')
    print(f'Final aerated fractions: {float((300 + recruited_a) / 400):.0%} versus {float((300 + recruited_b) / 400):.0%}')
    print('Both models reduce algebraically to V(x) = 900 + 300*x + 200*x^2.')


if __name__ == '__main__':
    main()
