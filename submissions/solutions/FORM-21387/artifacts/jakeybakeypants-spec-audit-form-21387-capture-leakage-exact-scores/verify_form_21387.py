from fractions import Fraction

IDENTITIES = 20


def capture_template(identity, session):
    return 2 * identity + session


def rank_one(gallery, probes):
    credit = Fraction(0)
    for identity, template in probes:
        scores = [int(template == candidate) for _, candidate in gallery]
        best = max(scores)
        winners = [label for (label, _), score in zip(gallery, scores) if score == best]
        if identity in winners:
            credit += Fraction(1, len(winners))
    return credit / len(probes)


def main():
    # Distinct images in the same capture session share a nuisance template.
    # Template equality is the exact dot product of one-hot capture features.
    images = [
        (identity, session, image, capture_template(identity, session))
        for identity in range(IDENTITIES)
        for session in range(2)
        for image in range(2)
    ]
    gallery = [(label, template) for label, session, image, template in images if session == 0 and image == 0]
    same_session = [(label, template) for label, session, image, template in images if session == 0 and image == 1]
    held_out_session = [(label, template) for label, session, image, template in images if session == 1 and image == 1]
    shared_score = rank_one(gallery, same_session)
    held_out_score = rank_one(gallery, held_out_session)
    gap = shared_score - held_out_score
    assert shared_score == 1
    assert held_out_score == Fraction(1, IDENTITIES)
    assert gap == Fraction(19, 20)
    print(f'Same-session, distinct-image rank-1: {shared_score * 100}%')
    print(f'Held-out-session rank-1: {held_out_score * 100}%')
    print(f'Exact score gap: {gap * 100} percentage points')


if __name__ == '__main__':
    main()
