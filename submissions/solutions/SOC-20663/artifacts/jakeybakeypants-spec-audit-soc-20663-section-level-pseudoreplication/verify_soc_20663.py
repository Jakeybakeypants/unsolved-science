from fractions import Fraction
from itertools import combinations
from math import comb


def fisher_two_sided(treated_successes, arm_size, total_successes):
    population = 2 * arm_size
    denominator = comb(population, arm_size)
    lower = max(0, arm_size - (population - total_successes))
    upper = min(arm_size, total_successes)

    def weight(k):
        return comb(total_successes, k) * comb(population - total_successes, arm_size - k)

    observed_weight = weight(treated_successes)
    return Fraction(sum(weight(k) for k in range(lower, upper + 1) if weight(k) <= observed_weight), denominator)


def main():
    # Every student's potential outcome is identical under treatment and control.
    # Three sections have 18 successes each; the other three have 2 each.
    potential = tuple(tuple((int(i < k), int(i < k)) for i in range(20)) for k in (18, 18, 18, 2, 2, 2))
    assignments = list(combinations(range(len(potential)), 3))
    arm_size = 3 * len(potential[0])
    total_successes = sum(y0 for section in potential for y0, y1 in section)
    assert all(y0 == y1 for section in potential for y0, y1 in section)

    def treated_successes(assignment):
        return sum(y1 for j in assignment for y0, y1 in potential[j])

    counts = [treated_successes(a) for a in assignments]
    distances = [abs(2 * k - total_successes) for k in counts]
    student_p = [fisher_two_sided(k, arm_size, total_successes) for k in counts]
    section_p = [Fraction(sum(d >= observed for d in distances), len(assignments)) for observed in distances]
    alpha = Fraction(1, 20)
    student_rejects = sum(p <= alpha for p in student_p)
    section_rejects = sum(p <= alpha for p in section_p)
    example = assignments.index((0, 1, 2))
    effect = Fraction(2 * counts[example] - total_successes, arm_size)

    print('True individual treatment effects: all zero')
    print(f'Example treated vs control successes: {counts[example]}/{arm_size} vs {total_successes - counts[example]}/{arm_size}')
    print(f'Example observed risk difference: {float(effect):.3f}')
    print(f'Example student-level Fisher p: {float(student_p[example]):.8g}')
    print(f'Example section-level randomization p: {float(section_p[example]):.3f}')
    print(f'Largest student-level Fisher p across assignments: {float(max(student_p)):.8g}')
    print(f'Exact null rejections at alpha=0.05: student-level {student_rejects}/{len(assignments)}, section-level {section_rejects}/{len(assignments)}')
    assert effect == Fraction(4, 5)
    assert section_p[example] == Fraction(1, 10)
    assert len(assignments) == student_rejects == 20 and section_rejects == 0


if __name__ == '__main__':
    main()
