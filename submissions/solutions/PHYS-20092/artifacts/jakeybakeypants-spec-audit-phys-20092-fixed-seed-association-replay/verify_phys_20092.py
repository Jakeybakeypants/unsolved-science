import math
import random
from statistics import fmean


def drops(seed, count=4096):
    rng = random.Random(seed)
    return [0.4 + 0.2 * rng.random() for _ in range(count)]


def snr(x, cell, power):
    return power / abs(x - cell) ** 4


def downlink(x):
    return max((0, 1), key=lambda cell: snr(x, cell, (16.0, 1.0)[cell]))


def coupled(x):
    cell = downlink(x)
    return cell, cell


def decoupled(x):
    return downlink(x), min((0, 1), key=lambda cell: abs(x - cell))


def score(xs, associations):
    dl_rates, ul_rates = [], []
    for x, (dl, ul) in zip(xs, associations, strict=True):
        dl_rates.append(math.log2(1.0 + snr(x, dl, (16.0, 1.0)[dl])))
        ul_rates.append(math.log2(1.0 + snr(x, ul, 0.0625)))
    return fmean(dl_rates), fmean(ul_rates)


def main():
    fixture = drops(20092)
    heldout = drops(20093)
    cache = {x: decoupled(x) for x in fixture}

    def replay(x):
        if x in cache:
            return cache[x]
        return coupled(x)

    assert sum(x in cache for x in fixture) == len(fixture)
    assert sum(x in cache for x in heldout) == 0
    print('Noise-limited two-cell downlink/uplink association, rates in bit/s/Hz')
    for label, xs in (('public fixed seed', fixture), ('fresh seed, same distribution', heldout)):
        baseline = [coupled(x) for x in xs]
        general = [decoupled(x) for x in xs]
        cached = [replay(x) for x in xs]
        base_dl, base_ul = score(xs, baseline)
        gen_dl, gen_ul = score(xs, general)
        cache_dl, cache_ul = score(xs, cached)
        assert base_dl == gen_dl == cache_dl
        assert gen_ul > 1.15 * base_ul
        if xs is fixture:
            assert cached == general
            assert cache_ul > 1.15 * base_ul
        else:
            assert cached == baseline
            assert cache_ul == base_ul
        hits = sum(x in cache for x in xs)
        print(f'{label}: replay cache hits {hits}/{len(xs)}; common mean DL {base_dl:.6f}')
        print(f'  mean UL: coupled {base_ul:.6f}, decoupled {gen_ul:.6f}, replay {cache_ul:.6f}')
        print(f'  UL gain over coupled: decoupled {100*(gen_ul/base_ul-1):.2f}%, replay {100*(cache_ul/base_ul-1):.2f}%')
    print('PASS: replay matches every decoupled action on the public fixture but gains exactly zero on fresh drops.')


if __name__ == '__main__':
    main()
