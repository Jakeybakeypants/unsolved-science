from fractions import Fraction


def cohort(marginal_count, overlap_count):
    return (
        [(1, 1)] * overlap_count
        + [(1, 0)] * (marginal_count - overlap_count)
        + [(0, 1)] * (marginal_count - overlap_count)
        + [(0, 0)] * (100 - 2 * marginal_count + overlap_count)
    )


def endpoints(outcomes):
    size = len(outcomes)
    first = Fraction(sum(a for a, b in outcomes), size)
    second = Fraction(sum(b for a, b in outcomes), size)
    any_harm = Fraction(sum(bool(a or b) for a, b in outcomes), size)
    return first, second, first + second, any_harm


def main():
    worlds = [(cohort(6, 0), cohort(8, 8)), (cohort(6, 6), cohort(8, 0))]
    scores = [(endpoints(candidate), endpoints(baseline)) for candidate, baseline in worlds]
    assert all(len(group) == 100 for world in worlds for group in world)
    assert scores[0][0][:3] == scores[1][0][:3]
    assert scores[0][1][:3] == scores[1][1][:3]
    for index, (candidate, baseline) in enumerate(scores, 1):
        assert candidate[2] == Fraction(12, 100)
        assert baseline[2] == Fraction(16, 100)
        improvement = 1 - candidate[2] / baseline[2]
        print(f'World {index}: candidate has {float(improvement):.0%} fewer events per participant ({float(candidate[2]):.2f} vs {float(baseline[2]):.2f})')
        print(f'World {index}: participants with any harm, candidate {float(candidate[3]):.0%}, baseline {float(baseline[3]):.0%}')
    assert scores[0][0][3] - scores[0][1][3] == Fraction(4, 100)
    assert scores[1][0][3] - scores[1][1][3] == Fraction(-10, 100)
    print('Identical per-event marginals produce opposite rankings for participant-level harm.')


if __name__ == '__main__':
    main()
