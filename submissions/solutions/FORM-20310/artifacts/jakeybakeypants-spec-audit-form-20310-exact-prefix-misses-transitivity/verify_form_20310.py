from fractions import Fraction


def prefix_images(interval, horizon):
    images = [interval]
    for _ in range(horizon):
        left, right = images[-1]
        assert 2 * right < 1
        images.append((2 * left, 2 * right))
    return images


def intersects(first, second):
    return max(first[0], second[0]) < min(first[1], second[1])


def main():
    for horizon in (4, 16, 64):
        source = (Fraction(0), Fraction(1, 4 * 2**horizon))
        target = (Fraction(1, 2), Fraction(3, 4))
        # Both sequences start with horizon copies of x -> 2*x mod 1.
        # Thereafter one continues doubling and the other uses the identity.
        doubling_prefix = prefix_images(source, horizon)
        identity_tail_prefix = prefix_images(source, horizon)
        assert doubling_prefix == identity_tail_prefix
        assert all(not intersects(image, target) for image in identity_tail_prefix)
        assert identity_tail_prefix[-1] == (Fraction(0), Fraction(1, 4))
        # Identity maps preserve that final image for every remaining time.
        hit_time = horizon + 2
        witness = Fraction(5, 8 * 2**hit_time)
        assert source[0] < witness < source[1]
        assert not intersects((Fraction(0), Fraction(1, 2)), target)
        hit = (2**hit_time * witness) % 1
        assert hit == Fraction(5, 8) and target[0] < hit < target[1]
        print(f'H={horizon}: identical maps and compositions through time {horizon}')
        print(f'  Identity tail: no hit at any time since the image freezes at (0, 1/4)')
        print(f'  Doubling tail: first hit at time {hit_time}, with x={witness} sent to {hit}')


if __name__ == '__main__':
    main()
