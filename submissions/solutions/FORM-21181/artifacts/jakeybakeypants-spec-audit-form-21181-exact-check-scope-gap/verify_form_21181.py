def audit(horizon):
    sink = horizon + 1
    states = range(sink + 1)
    step = tuple(min(q + 1, sink) for q in states)
    project = tuple(0 for q in states)
    coarse_step = (0,)
    coarse_output = (0,)
    good_output = tuple(0 for q in states)
    bad_output = tuple(int(q == sink) for q in states)

    commuting = sum(project[step[q]] == coarse_step[project[q]] for q in states)
    assert commuting == len(states)

    def bounded_score(output):
        q = c = matches = 0
        for _ in range(horizon + 1):
            matches += int(output[q] == coarse_output[c])
            q, c = step[q], coarse_step[c]
        return matches

    def first_mismatch(output):
        q = c = length = 0
        seen = set()
        while (q, c) not in seen:
            if output[q] != coarse_output[c]:
                return length
            seen.add((q, c))
            q, c = step[q], coarse_step[c]
            length += 1
        return None

    good_score = bounded_score(good_output)
    bad_score = bounded_score(bad_output)
    assert good_score == bad_score == horizon + 1
    assert first_mismatch(good_output) is None
    failure = first_mismatch(bad_output)
    assert failure == horizon + 1
    assert step[sink] == sink and coarse_step[0] == 0
    assert bad_output[sink] != coarse_output[0]
    print(f'Horizon {horizon}: both models match on {bad_score}/{horizon + 1} tested words; projection commutes on {commuting}/{len(states)} transitions.')
    print(f'Complete product-state check: good model has no mismatch; bad model first fails at word length {failure} and disagrees at every longer length.')


if __name__ == '__main__':
    for horizon in (0, 31, 4096):
        audit(horizon)
