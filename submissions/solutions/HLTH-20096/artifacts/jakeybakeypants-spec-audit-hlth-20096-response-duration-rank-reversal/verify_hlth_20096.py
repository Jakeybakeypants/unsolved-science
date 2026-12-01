def response_rates(early_responders, durable_responders, cohort_size):
    assert 0 <= durable_responders <= early_responders <= cohort_size
    return early_responders / cohort_size, durable_responders / cohort_size


def main():
    # Deterministic toy oncology simulator outputs on the same 100 cases.
    # Week 24 counts only cases with response sustained from week 4.
    baseline = response_rates(60, 50, 100)
    transient = response_rates(90, 10, 100)
    durable = response_rates(90, 80, 100)

    print('Candidate              Week 4 response   Sustained through week 24')
    for name, rates in [('Baseline', baseline), ('Transient candidate', transient), ('Durable candidate', durable)]:
        print(f'{name:22} {rates[0]:16.0%} {rates[1]:26.0%}')

    assert transient[0] == durable[0] > baseline[0]
    assert transient[1] < baseline[1] < durable[1]
    print(f'Transient candidate versus baseline: {100 * (transient[0] - baseline[0]):+.0f} percentage points early, {100 * (transient[1] - baseline[1]):+.0f} sustained')
    print(f'Identical early scores admit a {100 * (durable[1] - transient[1]):.0f}-percentage-point gap in sustained response')


if __name__ == '__main__':
    main()
