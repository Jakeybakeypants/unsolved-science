import math

# Literal encoding of HLTH-20402 verification.criteria:
# 'Two-stage validation: reproducible in-silico / analytical screening followed by
#  experimental lab confirmation or expert review.'
# The catalog supplies no observable, dataset, endpoint, threshold, panel size or
# independence rule, so the only checkable content is the boolean structure below.

def literal_verifier(sub):
    stage1 = bool(sub.get('in_silico_screen_passed'))
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2


def trivial_screen():
    # An 'analytical screening' that tests nothing about the eye or surgery.
    return sum([1, 2, 3]) == 6


def binom_tail(n, k, p):
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def main():
    results = {}

    # A. Empty claim passes
    sub_a = {'claim': '', 'in_silico_screen_passed': trivial_screen(), 'expert_review': True}
    results['A_empty_claim_passes'] = literal_verifier(sub_a)

    # B. Mutually contradictory claims both pass
    sub_b1 = {'claim': 'Optical keratoplasty protocol X improves graft survival',
              'in_silico_screen_passed': trivial_screen(), 'expert_review': True}
    sub_b2 = {'claim': 'Optical keratoplasty protocol X worsens graft survival',
              'in_silico_screen_passed': trivial_screen(), 'expert_review': True}
    results['B_contradictory_both_pass'] = literal_verifier(sub_b1) and literal_verifier(sub_b2)

    # C. Lab stage is skipped entirely (tier3_hybrid_lab not enforced)
    sub_c = {'claim': 'any', 'in_silico_screen_passed': True,
             'lab_confirmation': False, 'expert_review': True}
    results['C_no_lab_still_passes'] = literal_verifier(sub_c)

    # D. Self-reported flags: the verifier has no way to check them
    sub_d = {'claim': 'any', 'in_silico_screen_passed': True, 'lab_confirmation': True}
    results['D_self_reported_lab_flag_passes'] = literal_verifier(sub_d)

    # E. Unspecified panel size n and threshold k make the acceptance rate arbitrary.
    # Reviewers who approve a null claim with probability p=0.5.
    p = 0.5
    rates = []
    for n in range(1, 11):
        for k in range(1, n + 1):
            rates.append((binom_tail(n, k, p), n, k))
    rates.sort()
    lo, hi = rates[0], rates[-1]
    n_policies = len(rates)

    print('Literal-verifier tests (True means the submission is accepted):')
    for key, val in results.items():
        print('  %s: %s' % (key, val))
    print('Number of panel policies (n<=10, 1<=k<=n) consistent with the text: %d' % n_policies)
    print('Acceptance probability of a null claim, reviewer approval p=0.5:')
    print('  strictest policy  n=%d k=%d -> %.6f' % (lo[1], lo[2], lo[0]))
    print('  loosest policy    n=%d k=%d -> %.6f' % (hi[1], hi[2], hi[0]))
    print('  spread factor: %.0fx' % (hi[0] / lo[0]))

    assert all(results.values())
    assert hi[0] / lo[0] > 500
    print('PROOF: criteria accept empty and contradictory claims with no lab data, '
          'and the acceptance rate is unidentifiable from the spec.')


main()
