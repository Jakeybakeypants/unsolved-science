from fractions import Fraction


def pooled_screen(records):
    grand = sum(frame == 'grand challenge' for _, frame in records)
    return len(records), grand, len(records) - grand, Fraction(grand, len(records))


def role_rate(records, role):
    frames = [frame for observed_role, frame in records if observed_role == role]
    return Fraction(frames.count('grand challenge'), len(frames))


def main():
    roles = ['manager'] * 50 + ['consultant'] * 50
    frames = (['grand challenge'] * 40 + ['not an issue'] * 10
              + ['grand challenge'] * 10 + ['not an issue'] * 40)
    original = list(zip(roles, frames, strict=True))
    swapped = list(zip(roles[50:] + roles[:50], frames, strict=True))
    expected = (100, 50, 50, Fraction(1, 2))
    assert pooled_screen(original) == pooled_screen(swapped) == expected
    gaps = []
    for label, records in [('Original labels', original), ('Swapped labels', swapped)]:
        managers = role_rate(records, 'manager')
        consultants = role_rate(records, 'consultant')
        gap = managers - consultants
        gaps.append(gap)
        print(f'{label}: 50 managers and 50 consultants, pooled grand challenge rate 50%, manager rate {managers:.0%}, consultant rate {consultants:.0%}, manager minus consultant {100 * float(gap):+.0f} percentage points')
    assert gaps == [Fraction(3, 5), Fraction(-3, 5)]
    print(f'Identical pooled screening output, with a {100 * float(abs(gaps[0] - gaps[1])):.0f}-percentage-point change in the role contrast.')


if __name__ == '__main__':
    main()
