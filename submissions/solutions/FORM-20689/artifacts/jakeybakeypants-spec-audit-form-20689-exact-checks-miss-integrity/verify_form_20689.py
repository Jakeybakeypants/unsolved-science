from itertools import product


def main():
    modulus = 17
    pairs = list(product(range(modulus), repeat=2))
    honest_passes = 0
    checksum_accepts = 0
    full_match_accepts = 0
    false_accepts = 0
    false_accepts_per_input = set()

    for x, y in pairs:
        expected = ((x * x + y) % modulus, (x + y * y) % modulus)
        checksum = sum(expected) % modulus
        input_false_accepts = 0
        for candidate in pairs:
            accepted = sum(candidate) % modulus == checksum
            correct = candidate == expected
            honest_passes += int(accepted and correct)
            checksum_accepts += int(accepted)
            full_match_accepts += int(correct)
            input_false_accepts += int(accepted and not correct)
        false_accepts += input_false_accepts
        false_accepts_per_input.add(input_false_accepts)

    assert honest_passes == full_match_accepts == len(pairs) == 289
    assert checksum_accepts == 4913
    assert false_accepts == 4624
    assert false_accepts_per_input == {16}
    print(f'Honest outputs accepted by both checks: {honest_passes}/{len(pairs)}')
    print(f'Input-output pairs checked with exact modular arithmetic: {len(pairs) ** 2}')
    print(f'Accepted pairs: {checksum_accepts} by checksum, {full_match_accepts} by full equality')
    print(f'Incorrect pairs accepted by checksum: {false_accepts}, exactly 16 per input')


if __name__ == '__main__':
    main()
