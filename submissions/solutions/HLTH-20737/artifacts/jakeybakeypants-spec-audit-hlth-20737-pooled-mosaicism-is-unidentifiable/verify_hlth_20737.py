from fractions import Fraction
from random import Random


def pooled_signature(cells):
    # Each tuple gives the copy counts of two chromosome haplotypes in one cell.
    n = len(cells)
    return tuple(Fraction(sum(cell[h] for cell in cells), n) for h in range(2))


def abnormal_fraction(cells):
    return Fraction(sum(sum(cell) != 2 for cell in cells), len(cells))


def pooled_reads(signature, rng, n_reads=512):
    # Equal per-copy contribution, no cell tags. Simulate chromosome depth
    # and, optimistically, perfect haplotype assignment of target reads.
    a, b = signature
    reference_copies = 20
    p_target = float((a + b) / (reference_copies + a + b))
    p_b = float(b / (a + b))
    target = 0
    b_reads = 0
    for _ in range(n_reads):
        if rng.random() < p_target:
            target += 1
            b_reads += rng.random() < p_b
    return target, b_reads, n_reads - target


def main():
    disomic = [(1, 1)] * 6
    mosaic = [(1, 0)] * 3 + [(1, 2)] * 3
    s0, s1 = map(pooled_signature, (disomic, mosaic))
    y0, y1 = map(abnormal_fraction, (disomic, mosaic))
    assert s0 == s1 == (1, 1)
    assert (y0, y1) == (0, 1)
    # Equal signatures imply identical read laws at every depth under the
    # stated model. Common random numbers expose this equality case by case.
    pairs = [(pooled_reads(s0, Random(i)), pooled_reads(s1, Random(i)))
             for i in range(128)]
    assert all(left == right for left, right in pairs)
    assert len({left for left, _ in pairs}) > 1
    # Example read-only caller. Every deterministic read-only caller must
    # also give the same answer within a pair, whatever its decision rule.
    def call(reads):
        target, b_reads, _ = reads
        return int(abs(2 * b_reads - target) > 6)
    correct = sum(int(call(left) == 0) + int(call(right) == 1)
                  for left, right in pairs)
    assert correct == len(pairs)
    proxy_mae = sum(abs(2 - sum(s)) for s in (s0, s1)) / 2
    fraction_mae = (abs(0 - y0) + abs(0 - y1)) / 2
    assert proxy_mae == 0 and fraction_mae == Fraction(1, 2)
    print('Both biopsies: mean copy number 2, pooled B-allele fraction 0.5')
    print('Abnormal-cell fractions: 0.0 versus 1.0')
    print('Read-distribution total variation: 0 exactly under the pooled model')
    print(f'Matched read summaries: {len(pairs)}/{len(pairs)} pairs')
    print(f'Example read-only caller: {correct}/{2 * len(pairs)} correct')
    print('Balanced Bayes accuracy ceiling for any read-only caller: 50.0%')
    print(f'Always-disomic predictor: copy-number MAE={float(proxy_mae):.1f}; abnormal-cell-fraction MAE={float(fraction_mae):.1f}')


if __name__ == '__main__':
    main()
