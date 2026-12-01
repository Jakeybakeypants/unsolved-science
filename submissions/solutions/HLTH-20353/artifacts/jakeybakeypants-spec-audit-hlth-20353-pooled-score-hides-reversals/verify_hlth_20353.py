def interpret(source, case_number, baseline):
    if source == 'アレルギーがあります。':
        return 'An allergy is present.' if baseline else 'No allergy is present.'
    day = int(source.removeprefix('診察日は').removesuffix('日です。'))
    if baseline and case_number < 40:
        day = day % 28 + 1
    return f'The appointment is on day {day}.'


def score(cases, baseline):
    routine_errors = 0
    critical_errors = 0
    for case_number, (source, reference, critical) in enumerate(cases):
        if interpret(source, case_number, baseline) != reference:
            if critical:
                critical_errors += 1
            else:
                routine_errors += 1
    return routine_errors, critical_errors


cases = []
for index in range(990):
    day = index % 28 + 1
    cases.append((f'診察日は{day}日です。', f'The appointment is on day {day}.', False))
cases.extend([('アレルギーがあります。', 'An allergy is present.', True)] * 10)

baseline = score(cases, baseline=True)
candidate = score(cases, baseline=False)
critical_total = sum(critical for _, _, critical in cases)
for name, (routine_errors, critical_errors) in [('baseline', baseline), ('candidate', candidate)]:
    accuracy = 1 - (routine_errors + critical_errors) / len(cases)
    print(f'{name}: pooled exact accuracy={accuracy:.1%}; critical meaning reversals={critical_errors}/{critical_total}; weighted errors={routine_errors + 10 * critical_errors}')
assert baseline == (40, 0)
assert candidate == (0, 10)
assert sum(candidate) < sum(baseline)
assert candidate[1] > baseline[1]
assert candidate[0] + 10 * candidate[1] > baseline[0] + 10 * baseline[1]
