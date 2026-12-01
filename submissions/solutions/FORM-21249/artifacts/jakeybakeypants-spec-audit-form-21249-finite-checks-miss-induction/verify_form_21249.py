from fractions import Fraction
from itertools import product

CUTOFF = 10
HORIZON = 4096


def predict_last(history: tuple[int, ...]) -> int:
    return history[-1] if history else 0


def delayed_flip(history: tuple[int, ...], cutoff: int) -> int:
    prediction = predict_last(history)
    return prediction if len(history) <= cutoff else 1 - prediction


def main() -> None:
    checked = 0
    for length in range(CUTOFF + 1):
        for history in product((0, 1), repeat=length):
            assert delayed_flip(history, CUTOFF) == predict_last(history)
            checked += 1
    assert checked == 2 ** (CUTOFF + 1) - 1
    print(f'Exact agreement on every history of length 0 through {CUTOFF}: {checked}/{checked}')

    for bit in (0, 1):
        stream = (bit,) * (CUTOFF + HORIZON + 1)
        lengths = range(CUTOFF + 1, CUTOFF + HORIZON + 1)
        baseline_errors = sum(predict_last(stream[:n]) != stream[n] for n in lengths)
        candidate_errors = sum(delayed_flip(stream[:n], CUTOFF) != stream[n] for n in lengths)
        assert baseline_errors == 0
        assert candidate_errors == HORIZON
        print(f'Constant-{bit} stream, first disagreement at history length {CUTOFF + 1}')
        print(f'Baseline errors: {baseline_errors}/{HORIZON}; candidate errors: {candidate_errors}/{HORIZON}')
        print(f'Exact post-cutoff error-rate gap: {Fraction(candidate_errors - baseline_errors, HORIZON)}')


if __name__ == '__main__':
    main()
