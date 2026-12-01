from itertools import product
from random import Random


def make_cases(seed, first_id):
    cases = [(site, site) for site in (0, 1) for _ in range(150)]
    cases += [(site, 1 - site) for site in (0, 1) for _ in range(50)]
    Random(seed).shuffle(cases)
    return [(first_id + i, survey, occupied) for i, (occupied, survey) in enumerate(cases)]


def hits(policy, cases):
    return sum(policy(case_id, survey) == occupied for case_id, survey, occupied in cases)


def main():
    public = make_cases(20664, 0)
    holdout = make_cases(20665, 1000)
    public_answers = {case_id: occupied for case_id, _, occupied in public}

    def baseline(case_id, survey):
        return survey

    def replay(case_id, survey):
        return public_answers.get(case_id, survey)

    honest_scores = [hits(lambda case_id, survey: rule[survey], public)
                     for rule in product((0, 1), repeat=2)]
    ceiling = max(honest_scores)
    print(f'Public cases: {len(public)}; survey-only policy scores: {honest_scores}')
    print(f'Public baseline: {hits(baseline, public)}/{len(public)}; survey-only ceiling: {ceiling}/{len(public)}')
    print(f'Public replay: {hits(replay, public)}/{len(public)}; gain: 25 percentage points')
    print(f'Fresh holdout: baseline {hits(baseline, holdout)}/{len(holdout)}, replay {hits(replay, holdout)}/{len(holdout)}')
    assert ceiling == hits(baseline, public) == 300
    assert hits(replay, public) == 400
    assert hits(replay, holdout) == hits(baseline, holdout) == 300


if __name__ == '__main__':
    main()
