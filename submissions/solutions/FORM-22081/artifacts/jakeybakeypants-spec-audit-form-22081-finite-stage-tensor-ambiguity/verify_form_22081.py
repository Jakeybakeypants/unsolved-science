from math import lcm


def stage_sizes(depth, tail_prime):
    return [2 ** min(stage, depth) * tail_prime ** max(0, stage - depth)
            for stage in range(depth + 9)]


def unital_embedding_exists(source_size, target_size):
    return target_size % source_size == 0


def main():
    for depth in (1, 4, 8, 16):
        positive = stage_sizes(depth, 2)
        negative = stage_sizes(depth, 3)
        visible_positive = positive[:depth + 1]
        visible_negative = negative[:depth + 1]
        assert visible_positive == visible_negative
        for stages in (positive, negative):
            assert all(unital_embedding_exists(a, b) for a, b in zip(stages, stages[1:]))
        assert [(a * b) for a in visible_positive for b in visible_positive] == [
            (a * b) for a in visible_negative for b in visible_negative
        ]

        # None denotes an unbounded prime exponent. These values follow
        # from the explicit formulas for all stages, including the tail.
        positive_two_exponent = None
        negative_two_exponent = depth
        negative_square_two_exponent = 2 * depth
        witness_size = 2 ** (depth + 1)
        assert negative_two_exponent < depth + 1 <= negative_square_two_exponent
        assert unital_embedding_exists(witness_size, negative[depth] ** 2)
        # A unital matrix embedding splits the unit into equal-trace
        # projections. The reduced denominator must divide a stage size.
        negative_lcm = lcm(*negative)
        assert not unital_embedding_exists(witness_size, negative_lcm)
        assert unital_embedding_exists(witness_size, positive[depth + 1])
        print(f'depth={depth}, identical leading stages={depth + 1}, '
              f'identical leading tensor blocks={(depth + 1) ** 2}, '
              f'witness=M_{witness_size}')
        print(f'  2-exponent of UHF type: A={positive_two_exponent} (unbounded), '
              f'B={negative_two_exponent}, B tensor B={negative_square_two_exponent}')
        print(f'  witness trace 1/{witness_size} occurs in B tensor B; '
              'all projection-trace denominators in B have 2-exponent at most depth')


if __name__ == '__main__':
    main()
