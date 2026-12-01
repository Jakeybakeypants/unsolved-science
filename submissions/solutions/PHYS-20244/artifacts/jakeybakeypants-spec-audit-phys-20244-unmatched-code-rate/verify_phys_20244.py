from math import comb, isclose
from random import Random

P = 0.10
SLOTS = 21
FRAMES = 20000
WIDTHS = (3, 7)


def exact_ber(width):
    return sum(comb(width, k) * P**k * (1 - P)**(width - k)
               for k in range(width // 2 + 1, width + 1))


def main():
    rng = Random(20244)
    errors = dict.fromkeys(WIDTHS, 0)
    # Hard decisions on equiprobable OOK symbols with symmetric errors.
    # Each repetition block has a sparse parity-check matrix: row i checks
    # equality of adjacent symbols i and i+1. Decode by majority vote.
    for _ in range(FRAMES):
        flips = [int(rng.random() < P) for _ in range(SLOTS)]
        for width in WIDTHS:
            for start in range(0, SLOTS, width):
                bit = rng.getrandbits(1)
                ones = sum(bit ^ flips[j] for j in range(start, start + width))
                decoded = int(ones > width // 2)
                errors[width] += int(decoded != bit)

    results = {}
    print('Same 21 optical symbol slots per frame, paired channel errors, and equal expected optical power.')
    for width in WIDTHS:
        payload = SLOTS // width
        exact = exact_ber(width)
        measured = errors[width] / (FRAMES * payload)
        correct_bits_per_slot = payload * (1 - exact) / SLOTS
        assert abs(measured - exact) < 0.002
        results[width] = (exact, measured, correct_bits_per_slot)
        print(f'Repetition {width}: payload={payload} bits/frame, rate={payload}/{SLOTS}, exact BER={exact:.6f}, simulated BER={measured:.6f}, expected correct payload bits/slot={correct_bits_per_slot:.6f}')

    base, candidate = results[3], results[7]
    assert isclose(base[0], 0.028)
    assert isclose(candidate[0], 0.002728)
    assert candidate[0] < base[0] and candidate[1] < base[1]
    assert candidate[2] < base[2]
    print(f'Ranking reversal: candidate BER is {base[0] / candidate[0]:.2f}x lower, but expected correct payload bits/slot fall by {100 * (1 - candidate[2] / base[2]):.2f}%.')
    print('This tests the written acceptance rule with an illustrative baseline, not a deployed verifier.')


if __name__ == '__main__':
    main()
