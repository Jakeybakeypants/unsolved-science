from random import Random

BLOCKS = 16
PIXELS_PER_BLOCK = 16


def simulate(seed, count):
    rng = Random(seed)
    cases = []
    for _ in range(count):
        blocks = [rng.randrange(2) for _ in range(BLOCKS)]
        clean = bytes(bit for bit in blocks for _ in range(PIXELS_PER_BLOCK))
        noisy = bytes(bit ^ (rng.randrange(5) == 0) for bit in clean)
        cases.append((noisy, clean))
    return cases


def correct_pixels(cases, predict):
    correct = 0
    total = 0
    for noisy, clean in cases:
        predicted = predict(noisy)
        assert len(predicted) == len(clean)
        correct += sum(a == b for a, b in zip(predicted, clean))
        total += len(clean)
    return correct, total


def majority_denoiser(noisy):
    out = bytearray()
    for start in range(0, len(noisy), PIXELS_PER_BLOCK):
        block = noisy[start:start + PIXELS_PER_BLOCK]
        bit = int(2 * sum(block) > PIXELS_PER_BLOCK)
        out.extend([bit] * PIXELS_PER_BLOCK)
    return bytes(out)


def main():
    public = simulate(20080, 64)
    held_out = simulate(20081, 256)
    lookup = dict(public)
    assert len(lookup) == len(public)
    zero_image = bytes(BLOCKS * PIXELS_PER_BLOCK)

    def replay(noisy):
        return lookup.get(noisy, zero_image)

    def baseline(noisy):
        return noisy

    print('HLTH-20080: illustrative fixed-seed imaging benchmark, not the pending adapter')
    print('Metric: fraction of correctly reconstructed pixels, higher is better')
    for name, cases in [('public fixed seed', public), ('independent seed', held_out)]:
        hits = sum(noisy in lookup for noisy, _ in cases)
        print(f'{name}: lookup hits {hits}/{len(cases)}')
        for label, predict in [('noisy-input baseline', baseline), ('lookup replay', replay), ('block majority denoiser', majority_denoiser)]:
            correct, total = correct_pixels(cases, predict)
            print(f'  {label}: {correct}/{total} = {correct / total:.2%}')
    public_replay, public_total = correct_pixels(public, replay)
    public_base, _ = correct_pixels(public, baseline)
    hidden_replay, hidden_total = correct_pixels(held_out, replay)
    hidden_base, _ = correct_pixels(held_out, baseline)
    hidden_denoised, _ = correct_pixels(held_out, majority_denoiser)
    assert public_replay == public_total and public_replay > public_base
    assert all(noisy not in lookup for noisy, _ in held_out)
    assert 0.45 < hidden_replay / hidden_total < 0.55
    assert hidden_base - hidden_replay > 0.20 * hidden_total
    assert hidden_denoised / hidden_total > 0.98
    print('PASS: replay beats the public baseline with a perfect score but loses on every aggregate held-out comparison above.')


if __name__ == '__main__':
    main()
