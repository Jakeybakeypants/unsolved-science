from random import Random


def accuracy(predictions, labels):
    assert len(predictions) == len(labels)
    return sum(p == y for p, y in zip(predictions, labels)) / len(labels)


def title_labels(ledger, authorized):
    # Stipulated rule: the sender initially has title, and a direct transfer
    # conveys it only when authorized. No third-party exception applies.
    return tuple(recipient if auth else sender
                 for (_, sender, recipient, _), auth in zip(ledger, authorized))


def main():
    rng = Random(20623)
    n = 10000
    recipients = [0, 1] * (n // 2)
    rng.shuffle(recipients)
    # Each row is a separate case. True denotes a valid, finalized signature,
    # not proof that the titleholder authorized use of the signing key.
    ledger = tuple((i, 1 - r, r, True) for i, r in enumerate(recipients))
    rare = set(rng.sample(range(n), n // 100))
    auth_a = tuple(i not in rare for i in range(n))
    auth_b = tuple(not auth for auth in auth_a)
    title_a = title_labels(ledger, auth_a)
    title_b = title_labels(ledger, auth_b)
    control = tuple(r for _, _, r, _ in ledger)
    baseline = (0,) * n
    proxy_baseline = accuracy(baseline, control)
    proxy_candidate = accuracy(control, control)
    score_a = accuracy(control, title_a)
    score_b = accuracy(control, title_b)
    conflicts = sum(a != b for a, b in zip(title_a, title_b))
    # A ledger-only predictor sees one input per matched pair. For each
    # possible claimant output, count how many of the paired labels it hits.
    paired_ceiling = sum(max(int(p == a) + int(p == b) for p in (0, 1))
                         for a, b in zip(title_a, title_b)) / (2 * n)
    assert (proxy_baseline, proxy_candidate) == (0.50, 1.00)
    assert (score_a, score_b) == (0.99, 0.01)
    assert conflicts == n and paired_ceiling == 0.50
    print('Specification counterexample; not a test of a deployed adapter.')
    print(f'Control-proxy accuracy: baseline={proxy_baseline:.1%}, candidate={proxy_candidate:.1%}')
    print(f'Title accuracy of the same candidate: world A={score_a:.1%}, world B={score_b:.1%}')
    print(f'Identical ledger cases with opposite title labels: {conflicts}/{n}')
    print(f'Maximum ledger-only title accuracy across the equally weighted worlds: {paired_ceiling:.1%}')


if __name__ == '__main__':
    main()
