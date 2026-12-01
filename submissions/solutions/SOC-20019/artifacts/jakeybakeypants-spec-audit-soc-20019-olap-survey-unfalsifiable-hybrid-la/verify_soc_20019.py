import random
import statistics

# Faithful toy formalisation of SOC-20019's verification block:
#   tier   = tier3_hybrid_lab
#   adapter= protocol_peer_review
#   criteria = 'Two-stage validation: reproducible in-silico / analytical screening
#              followed by experimental lab confirmation OR expert review.'
# The catalog entry defines no observable, dataset, workload, metric, threshold or
# baseline, so the only checkable content is: (1) re-running gives the same output,
# (2) someone called a reviewer approves.

N_OBS = 30


def simulated_effect(rng):
    # Stand-in for 'does technique X improve OLAP query cost over Big Data?'.
    # TRUE effect is exactly zero: the data-generating process is pure noise.
    xs = [rng.gauss(0.0, 1.0) for _ in range(N_OBS)]
    return statistics.mean(xs)


def claim_improves(rng):
    return simulated_effect(rng) > 0.15   # claim: 'technique improves performance'


def claim_worsens(rng):
    return simulated_effect(rng) < -0.15  # claim: 'technique degrades performance'


def stage1_reproducible(claim, seed):
    # The only thing 'reproducible in-silico screening' can check without a spec.
    return claim(random.Random(seed)) == claim(random.Random(seed))


def find_seed(claim, start):
    # Submitter controls the seed: no pre-registered seed/held-out data in the spec.
    s = start
    while not claim(random.Random(s)):
        s += 1
    return s


def stage2(lab_confirmation, reviewers):
    # Literal reading of 'lab confirmation OR expert review'.
    # Reviewers are not required to be independent or to be anyone other than the submitter.
    if lab_confirmation:
        return True
    return len(reviewers) >= 1 and all(r['approve'] for r in reviewers)


def verifier(claim, seed, lab_confirmation, reviewers):
    return stage1_reproducible(claim, seed) and stage2(lab_confirmation, reviewers)


def main():
    self_review = [{'name': 'submitter', 'approve': True}]

    sA = find_seed(claim_improves, 0)
    sB = find_seed(claim_worsens, 0)
    okA = verifier(claim_improves, sA, False, self_review)
    okB = verifier(claim_worsens, sB, False, self_review)

    print('Process has true effect = 0 (pure noise).')
    print(f'Claim A (improves)  seed={sA:>4}  holds={claim_improves(random.Random(sA))}  VERIFIER ACCEPTS={okA}')
    print(f'Claim B (worsens)   seed={sB:>4}  holds={claim_worsens(random.Random(sB))}  VERIFIER ACCEPTS={okB}')
    print('Mutually contradictory claims both pass; zero lab experiments performed.')

    # Fixed-seed overfitting quantification on fresh seeds
    n = 2000
    fa = sum(claim_improves(random.Random(10_000 + i)) for i in range(n)) / n
    fb = sum(claim_worsens(random.Random(10_000 + i)) for i in range(n)) / n
    print(f'Fresh-seed support rate: A={fa:.3f}, B={fb:.3f} (each is mostly false, yet both were accepted)')

    # Degenerate submission: constant/empty claim is trivially reproducible
    empty = lambda rng: None
    okE = verifier(empty, 0, False, self_review)
    print(f'Empty/no-content claim accepted: {okE}')

    # Lab confirmation is meaningless for a software/survey topic yet the OR makes it optional
    print('Lab-confirmation requirement bypassed by OR with self-review:', stage2(False, self_review))

    assert okA and okB and okE
    assert fa < 0.5 and fb < 0.5
    print('PROOF: criteria accept contradictory, seed-tuned, or empty claims with no lab work.')


main()
